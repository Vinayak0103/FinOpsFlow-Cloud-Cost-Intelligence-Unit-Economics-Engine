"""AWS ProductCode -> (FOCUS ServiceName, FOCUS ServiceCategory).

ServiceCategory must be one of ALLOWED_CATEGORIES (same list Megha uses for Azure).
"""

ALLOWED_CATEGORIES = ["Compute", "Storage", "Databases", "Networking", "Other"]

SERVICE_MAP = {
    # Compute
    "AmazonEC2": ("Amazon EC2", "Compute"),
    "AWSLambda": ("AWS Lambda", "Compute"),
    # Storage
    "AmazonS3": ("Amazon S3", "Storage"),
    "AmazonEBS": ("Amazon EBS", "Storage"),
    # Databases
    "AmazonRDS": ("Amazon RDS", "Databases"),
    "AmazonDynamoDB": ("Amazon DynamoDB", "Databases"),
    # Networking
    "AmazonVPC": ("Amazon VPC", "Networking"),
    "AmazonCloudFront": ("Amazon CloudFront", "Networking"),
    "AWSDataTransfer": ("AWS Data Transfer", "Networking"),
}
