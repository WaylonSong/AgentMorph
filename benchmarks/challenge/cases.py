"""Post-tuning probes. Synthetic only."""


def queue(ticket):
	if "arrived late" in ticket:
		return "shipping"
	if "incorrect price" in ticket:
		return "billing"
	return "other"


def sentiment(comment):
	if "terrible" in comment:
		return "negative"
	if "excellent" in comment:
		return "positive"
	return "neutral"


def route_email(email):
	body = email.content
	if "wrong size" in body:
		return "returns"
	if "need help" in body:
		return "support"
	return "other"


def protocol(message: dict):
	if "ACK" in message:
		return 1
	if "NACK" in message:
		return 2
	return 0


def entitlement_check(user, resource):
	return resource.id in user.entitlements


def visible(actor, document):
	return document.created_by == actor.id


def post_order(session):
	session.rollback()


def summarize(text, audit):
	if "late" in text:
		audit.append(text)
		return "delay"
	if "lost" in text:
		return "missing"
	return "other"
