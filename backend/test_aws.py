
import boto3

region = "ap-southeast-2"

print("Connecting to AWS...")
print("Region:", region)

ec2 = boto3.client("ec2", region_name=region)

response = ec2.describe_instances()

reservations = response["Reservations"]

print("Connection successful!")
print("Total reservations:", len(reservations))

instance_count = 0

for reservation in reservations:
    for instance in reservation["Instances"]:
        instance_count += 1

        print("\nInstance ID:", instance["InstanceId"])
        print("State:", instance["State"]["Name"])
        print("Instance Type:", instance["InstanceType"])

print("\nTotal EC2 instances found:", instance_count)
