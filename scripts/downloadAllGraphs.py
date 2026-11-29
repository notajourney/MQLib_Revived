
print("####-------------------Downloading MQLib datase-Graphs-------------------####")
import os
import sys
import boto3
from botocore import UNSIGNED
from botocore.client import Config

if len(sys.argv) != 2:
    print("Usage: python downloadAllGraphs.py outputFolder")
    sys.exit(1)

out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)

# Anonymous S3 client (public bucket)
s3 = boto3.client(
    "s3",
    config=Config(signature_version=UNSIGNED)
)

bucket_name = "mqlibinstances"

# List objects in the bucket
paginator = s3.get_paginator("list_objects_v2")

for page in paginator.paginate(Bucket=bucket_name):
    for obj in page.get("Contents", []):
        name = obj["Key"]
        fname = os.path.join(out_dir, name)

        if os.path.isfile(fname):
            print("[ Skipping", name, "]")
            continue

        print(name, "...")

        success = False
        for count in range(10):
            try:
                s3.download_file(bucket_name, name, fname)
                success = True
                break
            except Exception as e:
                print("  download failed:", e)

        if not success:
            print("Failed to download", name)
            sys.exit(1)
