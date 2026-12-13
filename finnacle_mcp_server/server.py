"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: none (the tool takes no input)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input (the desk identifies who is asking). Returns a JSON list of expense claims
    for the requesting employee, sorted by expense_date newest first. Each claim has:
    - claim_id (string, e.g., "EXP-0031")
    - employee_id (string, e.g., "E012")
    - expense_date (string, YYYY-MM-DD format)
    - vendor (string, vendor name)
    - category (string, e.g., "meal", "local_conveyance", "client_entertainment")
    - amount (integer, rupees)
    - status (string, "pending" or "approved")
    - decided_by (string, approver ID or empty string for pending)
    - submitted_on (string, YYYY-MM-DD format)

    Returns empty list [] if the employee has no claims.
    """
    # Step 4: Get and validate the asker_id
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read and parse the CSV
    csv_path = Path("data/expense_claims.csv")
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter claims by employee_id
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Step 7: Sort by expense_date, newest first
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Step 8: Convert amount to integer
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 9: Validate input and return JSON
    checked = GetMyExpenseClaimsInput()
    return json.dumps(my_claims, ensure_ascii=False)
