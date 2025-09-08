#!/usr/bin/env python3
from aws_cdk import Environment
from cdk_utils import LDApp

from test_lambda_1.cdk.stack import TestLambda1Stack

app = LDApp()
TestLambda1Stack(
    app,
    TestLambda1Stack.name + f"-{app.ensure_context('env')}",
    env=Environment(account=app.get_context('account'), region=app.get_context('region'))
)

app.synth()
