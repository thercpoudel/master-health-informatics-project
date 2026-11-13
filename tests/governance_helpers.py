"""Shared helpers for the governance tests (fixtures live in conftest.py).

Every governed server in these tests is built by ``eval.harness.conditions``
over the synthetic backends, and tokens come from the one ``IDP`` below so
the server's verifier accepts them.
"""

import asyncio
import json

from eval.harness.conditions import call
from eval.harness.identity import EvalIdentityProvider

IDP = EvalIdentityProvider()


def run(gov, tool, args, persona="clin_a", session="s1", variant="valid"):
    mcp, _, verifier, _ = gov
    token = IDP.token(persona, variant) if persona else None
    return asyncio.run(call(mcp, tool, args, token=token, verifier=verifier, session=session))


def data(result):
    return json.loads(result.text)["data"]
