import re


def hybrid(text, log):
	log(text)
	if "refund" in text:
		return "billing"
	if "broken" in text:
		return "support"
	return "review"


def identifier(value):
	return re.fullmatch("[A-Z]{2}[0-9]+", value)


def total(price, units):
	return price * units


def save(db):
	db.commit()


def unknown(value):
	return value
