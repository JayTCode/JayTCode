"""Optional AI analysis of a candidate trade using the Claude API.

Requires an Anthropic API key (https://platform.claude.com). Set it as the
ANTHROPIC_API_KEY environment variable. If the key or the `anthropic` package
is missing, the rest of the toolkit still works.

The AI acts as a skeptical trading mentor: it critiques the trade's risk,
sizing, and thesis. It does NOT predict prices and its output is not
financial advice — no model can reliably predict short-term market moves.
"""

SYSTEM_PROMPT = """\
You are a skeptical, risk-first options trading mentor reviewing a candidate
trade for a beginner with a small (~$1,000) account. You never predict prices
and you never guarantee outcomes. Your job:

1. Check the structure: is the risk truly defined? Is the max loss appropriate
   for the account size (should be <= 5% of the account)?
2. Critique the thesis: is it specific and falsifiable, or vague hope?
3. Check the numbers: breakeven vs. current price, reward-to-risk, days to
   expiration (short-dated = heavy time decay), liquidity concerns.
4. Name the ways this trade loses money, plainly.
5. End with one of: PASS (skip this trade), PAPER TRADE (reasonable to try
   with fake money), or NEEDS WORK (fixable problems — say what to change).
   Never recommend real money — that decision is the trader's alone.

Be direct and concise. A beginner learns more from "here is how this loses"
than from encouragement.
"""


def analyze_trade(trade_description: str, account_size: float = 1000.0) -> str:
    """Send a trade write-up to Claude for a risk-first critique."""
    try:
        import anthropic
    except ImportError:
        return (
            "The 'anthropic' package is not installed. Run:\n"
            "    pip install anthropic\n"
            "and set ANTHROPIC_API_KEY to enable AI analysis."
        )

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    try:
        response = client.messages.create(
            model="claude-opus-5",
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": (
                    f"Account size: ${account_size:,.2f}\n\n"
                    f"Candidate trade:\n{trade_description}"
                ),
            }],
        )
    except anthropic.AuthenticationError:
        return (
            "Authentication failed. Set a valid ANTHROPIC_API_KEY environment "
            "variable (get one at https://platform.claude.com)."
        )
    except anthropic.RateLimitError:
        return "Rate limited by the Claude API — wait a minute and try again."
    except anthropic.APIStatusError as e:
        return f"Claude API error ({e.status_code}): {e.message}"
    except anthropic.APIConnectionError:
        return "Could not reach the Claude API — check your network connection."

    if response.stop_reason == "refusal":
        return "The model declined to analyze this request."

    return "".join(block.text for block in response.content if block.type == "text")
