# Test Lambda 1 Lambda

![badge](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/DevOps-LiveData/313866974572f8f9d2f0f457dcec948a/raw/flake8_main_test-lambda-1.json) ![badge](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/DevOps-LiveData/313866974572f8f9d2f0f457dcec948a/raw/pipaudit_main_test-lambda-1.json) ![badge](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/DevOps-LiveData/313866974572f8f9d2f0f457dcec948a/raw/coverage_main_test-lambda-1.json)

## Objective
This example repository can be used to get a headstart on the scaffolding required to deploy an AWS Lambda function.

The Lambda function provided has sample API and it checks for proper authentication and authorization.
There is a custom permission to control access from the browser.
And there is a custom scope to control access from a backend client like an authorized third-party API.

## AWS Resource Diagram

![AWS Resource Diagram Diagram (dark)](./docs/output/dark/test-lambda-1.svg)

## Deployment

### Deploy Shared Resources

Deploy the [Shared Application Resources repository](https://github.com/LiveData-Inc/shared-application-resources])
This will create necessary resources including the ALB and Cognito User Pool.
Note the value of the "env" parameter that is provided for this `CDK deploy` command.

```
C:> REM sample shared resources deployment command
C:> cdk deploy --all --require-approval never -c env=test
```

### Deploy Environment App

Deploy an environment application, for example the
[ECMC Cloud Deployment](https://github.com/LiveData-Inc/ecmc-cloud-deployment) app.
This will create necessary resources including the BFF Authentication Lambda function.
Note the value of the "env" parameter that is provided for this `CDK deploy` command.

```
C:> REM sample environment app deployment command
C:> cdk deploy --all --require-approval never -c env=test-ech
```

### Deploy test-lambda-1 Lamba

The Test Lambda 1 Lambda function would typically go into the same env as the Environment App

There are some values in the `cdk.json` file in the root directory of the repository that need to
reflect the `env` arguments in the deploy commands above.  For example:

```json
{
  "app": "python app.py",
  "context": {
    "test-ech": {
        // lines skipped...
        "ENV_LOOKUP:UserPoolId": "test",
        "ENV_LOOKUP:AlbListenerArns": "test",
        "ENV_LOOKUP:AlbOffsetMapping": "test"
      }
    }
  }
}
```

Here is a sample deploy command:

```
C:> REM sample test-lambda-1 Lambda deployment command
C:> cdk deploy --all --require-approval never -c env=test-ech
```

## Automated Testing

### Unit Tests

The unit tests verify that the `get` method correctly returns calling entity, the version value stored in the lambda's
environment variables, and the deployment timestamp value stored in the lambda's environment variables.

```
C:> REM sample unit test run for the test-lambda-1 Lambda
C:> pytest
```

### Integration Tests

The integration test is file `python tests\integration\test_backend_authorization.py`.
You must be logged into the AWS account in which the apps are deployed.
Specify the environment name(s) used when deploying the shared resources and environment app.
The integration test demonstrates the backend authentication checking on the Lambda function's FastAPI endpoints.

```
C:> REM sample integration test run for the test-lambda-1 Lambda
C:> python tests\integration\test_backend_authorization.py --env=test-ech --shared-env=test
```

## Local "Live" Testing
The lambda_handler.py can served as a local website to run the business logic locally.
This relies on the file `src/test_lambda_1/lambda_src/.env` for environment variables.
Start the local site with
```
C:> python src\test_lambda_1\lambda_src\lambda_handler.py
```
See the `version` endpoint at
```
http://localhost:8000/analytics/api/v1/protected/version
```
