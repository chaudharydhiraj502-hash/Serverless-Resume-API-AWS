# Serverless Resume API on AWS

A deployable AWS serverless REST API built with API Gateway, Python AWS Lambda, and DynamoDB. Resume content is stored in a JSON seed file and loaded into DynamoDB. API Gateway requires an API key and applies usage-plan throttling and quota limits.

> **Personal data:** This starter project uses clearly fictional placeholder resume data. Replace `data/resume.json` with your own approved resume details before deployment. Do not publish private contact information unless you intend it to be public.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/personal` | Personal/profile information |
| GET | `/experience` | Work experience |
| GET | `/education` | Education history |
| GET | `/skills` | Skills |

All endpoints require `x-api-key: YOUR_API_KEY`.

## Architecture

- Amazon API Gateway REST API exposes four GET resources.
- API Gateway uses an API key and usage plan with throttling and a monthly quota.
- One Python Lambda handles requests and queries DynamoDB.
- DynamoDB table uses `PK` (partition key) and `SK` (sort key).
- `data/resume.json` is the source resume document; `scripts/seed_dynamodb.py` loads it into DynamoDB.

See `diagrams/architecture.mmd`.

## Project layout

```text
serverless-resume-api-aws/
├── template.yaml
├── src/
│   └── app.py
├── data/
│   └── resume.json
├── scripts/
│   └── seed_dynamodb.py
├── tests/
│   └── test_app.py
├── diagrams/
│   └── architecture.mmd
├── requirements-dev.txt
└── SUBMISSION_NOTE.txt
```

## Requirements

- AWS CLI v2 configured for a sandbox account
- AWS SAM CLI
- Python 3.11
- Permission to create CloudFormation, API Gateway, Lambda, DynamoDB, IAM, and CloudWatch Logs resources

## Local tests

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests mock DynamoDB and do not require AWS credentials.

## Build and deploy

Review `data/resume.json` and replace placeholders first.

```bash
sam validate --lint
sam build
sam deploy --guided
```

Suggested guided deployment values:
- Stack name: `serverless-resume-api`
- AWS Region: choose your preferred region
- Confirm changes before deploy: Y
- Allow SAM CLI IAM role creation: Y
- Save arguments to configuration: Y

The stack outputs the API base URL, API key ID, and DynamoDB table name. Retrieve the API key value securely:

```bash
aws apigateway get-api-key --api-key API_KEY_ID_FROM_OUTPUT --include-value
```

Treat the API key like a password. Do not commit it to GitHub, screenshots, or source code.

## Seed DynamoDB from JSON

After deployment, install dependencies and run:

```bash
python scripts/seed_dynamodb.py --file data/resume.json --table TABLE_NAME_FROM_OUTPUT --region YOUR_AWS_REGION
```

The script writes the JSON sections using `PK=RESUME` and sort keys `PERSONAL`, `EXPERIENCE`, `EDUCATION`, and `SKILLS`.

## Call the API

```bash
curl -H "x-api-key: YOUR_API_KEY" API_BASE_URL/personal
curl -H "x-api-key: YOUR_API_KEY" API_BASE_URL/experience
curl -H "x-api-key: YOUR_API_KEY" API_BASE_URL/education
curl -H "x-api-key: YOUR_API_KEY" API_BASE_URL/skills
```

Without a valid API key, API Gateway should return `403 Forbidden`. Repeated requests are subject to usage-plan throttling and quota.

## Security notes

- The Lambda execution role grants only `dynamodb:GetItem` on the table and basic CloudWatch logging.
- API key authentication is intended for usage identification and throttling, not as a replacement for user authentication or authorization.
- Do not place secrets or private data in the API response.
- Enable AWS WAF, TLS custom domains, access logging, alarms, and stronger identity-based authorization for production use.
- API Gateway usage-plan quotas and throttles are best-effort targets, not hard cost or security boundaries.

## Cleanup

```bash
sam delete
```

Confirm the stack name and region before deletion. Export any data you need first.
