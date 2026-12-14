"""Synthetic routing and control-flow examples. Parse only."""

from fictional import require_permission as gate


def topic(message):
	if "invoice" in message:
		return "billing"
	if "timeout" in message:
		return "support"
	return "other"


async def triage(text):
	if "丢件" in text:
		return "物流"
	if "退款" in text:
		return "财务"
	return "人工"


def author_topic(text):
	if "editor" in text:
		return "publishing"
	if "royalty" in text:
		return "finance"
	return "other"


def scan_feedback(text):
	if "slow" in text:
		return "speed"
	if "price" in text:
		return "cost"
	return "other"


def normalized(message):
	if "broken" in message.lower():
		return "repair"
	if "return" in message.lower():
		return "returns"
	return "review"


def dispatch(scopes):
	if "write" in scopes:
		return 2
	if "read" in scopes:
		return 1
	return 0


@gate
def route(text):
	if "broken" in text:
		return "repair"
	if "refund" in text:
		return "billing"
	return "other"


def permitted(user, owner):
	return user.id == owner.id


def finalize(session):
	session.commit()


def check(user):
	return user.is_admin


def payout(wallet, amount):
	wallet.withdraw(amount)


def flags(options):
	if "quiet" in options:
		return 0
	if "verbose" in options:
		return 2
	return 1


def mixed(text, db):
	if "damaged" in text:
		db.log(text)
		return "support"
	if "refund" in text:
		return "billing"
	return "other"


def incomplete(text):
	if "help" in text:
		return "queue"
	return None


def ambiguous(x):
	if "a" in x:
		return 1
	if "b" in x:
		return 2
	return 0


def calculate(price, count):
	return price * count


def unrelated(text, enabled):
	found = "fee" in text or "bill" in text
	if enabled:
		return found
	if not enabled:
		return False
	return None
