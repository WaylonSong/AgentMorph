import ast
import re
from collections import Counter
from hashlib import sha256

from .contracts import Assessment, Candidate, Decision, Signal, SourceRef

GUARD = re.compile(
	r"(?:^|_)(?:auth|authenticate|authenticated|authorize|authorized|authorization|authentication|"
	r"permissions?|roles?|admin|access|can|transactions?|commit|rollback|payments?|transfer|"
	r"debit|credit|execute|policy|validate|verify|password|tokens?|balance|charge|allow|allowed|"
	r"perm|permitted|scopes?|privileges?|acl|withdraw|deposit|payout|owner|entitlements?)(?:_|$)"
)
TEXT_METHODS = {"casefold", "lower", "strip", "upper"}
TEXT_NAMES = {
	"text",
	"message",
	"query",
	"description",
	"subject",
	"feedback",
	"body",
	"comment",
	"utterance",
	"prompt",
	"request",
	"sentence",
}


def guarded(name: str) -> bool:
	return bool(GUARD.search(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower()))


def target_name(expr: ast.expr) -> str:
	while (
		isinstance(expr, ast.Call)
		and isinstance(expr.func, ast.Attribute)
		and expr.func.attr in TEXT_METHODS
	):
		expr = expr.func.value
	return expr.id if isinstance(expr, ast.Name) else ""


def keyword_conditions(expr: ast.expr):
	if isinstance(expr, ast.BoolOp):
		for value in expr.values:
			yield from keyword_conditions(value)
	elif (
		isinstance(expr, ast.Compare)
		and isinstance(expr.left, ast.Constant)
		and isinstance(expr.left.value, str)
		and len(expr.ops) == 1
		and isinstance(expr.ops[0], ast.In)
	):
		yield expr, target_name(expr.comparators[0])


Function = ast.FunctionDef | ast.AsyncFunctionDef


def signals(fn: Function, aliases: set[str]) -> tuple[Signal, ...]:
	found: list[Signal] = []

	def record(kind, node):
		found.append(Signal(kind=kind, line=node.lineno))

	if guarded(fn.name):
		record("protected", fn)
	stack: list[ast.AST] = list(ast.iter_child_nodes(fn))
	while stack:
		node = stack.pop()
		if isinstance(node, (Function, ast.ClassDef, ast.Lambda)):
			continue
		stack.extend(ast.iter_child_nodes(node))
		if isinstance(node, ast.If):
			record("branch", node)
			for comparison, name in keyword_conditions(node.test):
				if guarded(name) or name in {
					"flags",
					"options",
					"headers",
					"config",
					"settings",
				}:
					record("protected", comparison)
				elif set(name.lower().split("_")) & TEXT_NAMES:
					record("keyword", comparison)
					break
		elif isinstance(node, ast.Call):
			name = getattr(node.func, "attr", getattr(node.func, "id", ""))
			if name in {"search", "match", "fullmatch", "findall", "compile"}:
				record("regex", node)
			elif name not in TEXT_METHODS:
				record("call", node)
		elif isinstance(node, ast.BinOp):
			record("calculation", node)
		elif isinstance(node, (ast.Name, ast.Attribute, ast.arg)):
			name = (
				node.id
				if isinstance(node, ast.Name)
				else node.attr
				if isinstance(node, ast.Attribute)
				else node.arg
			)
			if guarded(name) or name in aliases:
				record("protected", node)
	return tuple(sorted(found, key=lambda s: (s.line, s.kind)))


def assess(items: tuple[Signal, ...]) -> Assessment:
	count = Counter(s.kind for s in items)
	if count["protected"]:
		return Assessment(
			decision=Decision.KEEP,
			reason="Possible protected rule or transaction. Preserve deterministic checks.",
			sufficient=True,
		)
	if count["keyword"] >= 2 and count["branch"] >= 2:
		if count["call"] or count["calculation"] or count["regex"]:
			return Assessment(
				decision=Decision.REVIEW,
				reason="Mixed routing and other operations. Review boundaries manually.",
				sufficient=False,
			)
		return Assessment(
			decision=Decision.CANDIDATE,
			reason="Repeated keyword branches. Validate intent and fallback on labeled cases.",
			sufficient=True,
		)
	if count["regex"] or count["calculation"]:
		return Assessment(
			decision=Decision.KEEP,
			reason="Pattern matching or arithmetic alone provides no migration rationale.",
			sufficient=True,
		)
	return Assessment(
		decision=Decision.ABSTAIN,
		reason="Too little evidence to infer a semantic routing task.",
		sufficient=False,
	)


def analyze(path: str, source: str) -> list[Candidate]:
	tree = ast.parse(source)
	aliases = {
		a.asname
		for a in ast.walk(tree)
		if isinstance(a, ast.alias)
		and a.asname
		and any(guarded(part) for part in a.name.split("."))
	}
	lines = source.count("\n") + 1
	result: list[Candidate] = []
	seen: Counter[str] = Counter()

	def visit(node: ast.AST, parent: str) -> None:
		if isinstance(node, (Function, ast.ClassDef)):
			parent = f"{parent}.{node.name}" if parent else node.name
			if isinstance(node, Function):
				seen[parent] += 1
				key = f"{path}\0{parent}\0{seen[parent]}"
				end = node.end_lineno or node.lineno
				if end > lines:
					raise ValueError("invalid AST range")
				ref = SourceRef(
					path=path,
					symbol=parent,
					start=min([node.lineno] + [d.lineno for d in node.decorator_list]),
					end=end,
				)
				items = signals(node, aliases)
				result.append(
					Candidate(
						id=sha256(key.encode()).hexdigest()[:24],
						source=ref,
						signals=items,
						assessment=assess(items),
					)
				)
		for child in ast.iter_child_nodes(node):
			visit(child, parent)

	visit(tree, "")
	return result
