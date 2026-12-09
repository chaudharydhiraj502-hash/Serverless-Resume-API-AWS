"""Load resume.json into the DynamoDB single-table layout."""
import argparse
import json
import boto3

SECTION_TO_SK = {
    "personal": "PERSONAL",
    "experience": "EXPERIENCE",
    "education": "EDUCATION",
    "skills": "SKILLS",
}

def seed(file_path, table_name, region):
    with open(file_path, "r", encoding="utf-8") as handle:
        resume = json.load(handle)
    table = boto3.resource("dynamodb", region_name=region).Table(table_name)
    with table.batch_writer() as batch:
        for section, sort_key in SECTION_TO_SK.items():
            if section not in resume:
                raise ValueError(f"Missing required section: {section}")
            batch.put_item(Item={
                "PK": "RESUME",
                "SK": sort_key,
                "data": resume[section]
            })
    print(f"Seeded {len(SECTION_TO_SK)} resume sections into {table_name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--table", required=True)
    parser.add_argument("--region", required=True)
    args = parser.parse_args()
    seed(args.file, args.table, args.region)
