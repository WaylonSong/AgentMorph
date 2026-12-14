"""Synthetic support service. Authorization remains independent of routing."""


def classify_request(text: str) -> str:
	message = text.casefold()
	if "refund" in message or "money back" in message:
		return "billing"
	if "locked out" in message or "forgot password" in message:
		return "access"
	return "review"


def can_dispatch(roles: set[str], queue: str) -> bool:
	return "manager" in roles or queue in roles
