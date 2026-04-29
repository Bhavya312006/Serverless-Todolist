# Serverless-Todolist
Serverless To-Do Application

## Overview

This is a serverless To-Do application built using AWS SAM (Serverless Application Model), AWS Lambda, and DynamoDB. The application allows users to create, view, and manage tasks through a simple web interface.

## Features

* Add new tasks
* View existing tasks
* Serverless architecture (no server management required)
* Uses AWS Lambda for backend logic
* Uses DynamoDB for data storage
* Exposes API using AWS HTTP API

## Tech Stack

* Python 3.11
* AWS Lambda
* AWS SAM
* DynamoDB
* API Gateway (HTTP API)
* Boto3 (AWS SDK for Python)

## Prerequisites

* AWS CLI configured
* AWS SAM CLI installed
* Python 3.11 installed
* Existing DynamoDB table named `Todos`

## Environment Variables

* `TABLE_NAME` = DynamoDB table name (default: Todos)
* `REGION` = AWS region (default: ap-south-1)

## How to Run Locally

```bash
sam build
sam local start-api
```

Then open:

```
http://127.0.0.1:3000
```

## Deployment

```bash
sam deploy --guided
```

Follow the prompts to deploy the application to AWS.

## API Endpoint

After deployment, the API URL will be shown in the output:

```
Outputs -> ApiUrl
```

## Notes

* Ensure the DynamoDB table exists before deployment.
* The Lambda function has CRUD permissions for the table.
* CORS is enabled for all origins.

## Future Improvements

* Add authentication (AWS Cognito)
* Improve UI design
* Add task update and delete features
* Pagination for large datasets
