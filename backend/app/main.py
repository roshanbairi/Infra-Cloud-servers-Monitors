
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import boto3
from botocore.exceptions import ClientError, BotoCoreError
from app.database import Base, engine, get_db
from app.models import Server
from app.schemas import ServerCreate

# Create missing database tables
Base.metadata.create_all(bind=engine)

# FastAPI application
app = FastAPI(
    title="CloudOps Sentinel API",
    description="Cloud infrastructure monitoring backend",
    version="1.0.0"
)

# Allow React frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CloudOps Sentinel"
    }


# Get monitoring metrics
@app.get("/api/metrics")
def get_metrics(db: Session = Depends(get_db)):
    total_servers = db.query(Server).count()

    return {
        "cpu_usage": 65,
        "memory_usage": 78,
        "disk_usage": 42,
        "active_servers": total_servers
    }


# Get all servers FROM POSTGRESQL
@app.get("/api/servers")
def get_servers(db: Session = Depends(get_db)):
    servers = db.query(Server).order_by(Server.id).all()

    return [
        {
            "id": server.id,
            "hostname": server.hostname,
            "ip_address": server.ip_address,
            "cpu": float(server.cpu_usage),
            "memory": float(server.memory_usage),
            "status": server.status
        }
        for server in servers
    ]


# Add server TO POSTGRESQL
@app.post("/api/servers")
def add_server(
    server: ServerCreate,
    db: Session = Depends(get_db)
):
    new_server = Server(
        hostname=server.hostname,
        ip_address=server.ip_address,
        cpu_usage=0,
        memory_usage=0,
        status="Running"
    )

    try:
        db.add(new_server)
        db.commit()
        db.refresh(new_server)

        return {
            "message": "Server added successfully",
            "server": {
                "id": new_server.id,
                "hostname": new_server.hostname,
                "ip_address": new_server.ip_address,
                "cpu": float(new_server.cpu_usage),
                "memory": float(new_server.memory_usage),
                "status": new_server.status
            }
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A server with this IP address already exists"
        )


# Delete server FROM POSTGRESQL
@app.delete("/api/servers/{server_id}")
def delete_server(
    server_id: int,
    db: Session = Depends(get_db)
):
    server = db.query(Server).filter(
        Server.id == server_id
    ).first()

    if server is None:
        raise HTTPException(
            status_code=404,
            detail="Server not found"
        )

    db.delete(server)
    db.commit()

    return {
        "message": "Server deleted successfully",
        "server_id": server_id
    }


# Temporary database diagnostic endpoint
@app.get("/debug/database")
def debug_database(db: Session = Depends(get_db)):
    from sqlalchemy import text

    result = db.execute(text("""
        SELECT
            current_database(),
            current_user,
            inet_server_port(),
            inet_server_addr(),
            COUNT(*)
        FROM public.servers
    """)).fetchone()

    return {
        "database": result[0],
        "username": result[1],
        "port": result[2],
        "address": str(result[3]),
        "server_count": result[4]
    }
 # Add AWS endpoint
 
@app.get("/api/aws/instances")
def get_aws_instances():

    try:
        # Connect to AWS EC2
        ec2 = boto3.client(
            "ec2",
            region_name="ap-southeast-2"
        )

        # Retrieve EC2 instances
        response = ec2.describe_instances()

        instances = []

        # Process the AWS response
        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:

                instances.append({
                    "instance_id": instance["InstanceId"],
                    "instance_type": instance["InstanceType"],
                    "state": instance["State"]["Name"],
                    "availability_zone": instance["Placement"]["AvailabilityZone"]
                })

        return {
            "total_instances": len(instances),
            "instances": instances
        }

    except (ClientError, BotoCoreError) as error:
        raise HTTPException(
            status_code=502,
            detail=f"AWS connection error: {str(error)}"
        )