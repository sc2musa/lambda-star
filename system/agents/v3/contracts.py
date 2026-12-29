"""Review decisions are enforced independently of the model's approve flag."""
import ast
import json
from pathlib import Path
import sys

from .storage import inside, inventory, read, require, sha
from .evaluation import validate_criteria
from .strategy_contracts import current_contract, validate_analysis, validate_implementation, validate_strategy

RUNTIME = Path(__file__).resolve().parents[2] / 'runtime'
sys.path.insert(0, str(RUNTIME))
from sc2_zvz.code_policy import PolicyInstance, bundle_identity  # noqa: E402,F401

# A new round always works against the runtime that will load and play its candidate.
INTERFACE_FILES = {'API.md': RUNTIME / 'generator_interface/API.md',
                   'code_policy.py': RUNTIME / 'sc2_zvz/code_policy.py',
                   'ids.json': RUNTIME / 'generator_interface/ids.json'}

ROLES = ('planner_agent', 'coding_agent', 'critic_agent')
CALL_ROLES = (*ROLES, 'solo_agent')
# Ablation arms frozen in ROUND.json 'ablation'; a round without the key is the full workflow.
#   no_postmortem: no Critic post-game analysis; the Critic pre-game review remains.
#   no_critic:     no Critic at all; a mechanically valid Coding candidate enters games.
#   single_agent:  one solo_agent call plans and implements; no Critic.
ABLATIONS = ('full', 'no_postmortem', 'no_critic', 'single_agent')
CRITIC_FREE = ('no_critic', 'single_agent')
COMMON = {'response.md', 'tool_journal.json'}


def level(value):
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip().split()[0].strip(':;,.-').lower()


def nonempty(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + ' must be nonempty text')


def evidence_text(value, label):
    entries = value if isinstance(value, list) else [value]
    require(bool(entries), label + ' must contain evidence')
    for entry in entries:
        nonempty(entry, label)


# Frozen per round in ROUND.json protocol.review_gate (absent: strict).
#   strict:    the Critic's blocking flag, any correctness/plan issue and critical/high/medium severity block.
#   high_only: only critical/high severity blocks; medium/low issues stay recorded as nonblocking feedback.
REVIEW_GATES = ('strict', 'high_only')
# project_notes=false (later runs on) keeps the repository's AGENTS.md out of the prompts of the claude backend.
PROTOCOL_KEYS = {'review_gate', 'lenient_empty_lists', 'game_time_limit_seconds', 'retain_parent', 'project_notes',
                 'evidence', 'version_note'}
# What a role sees of the played games: every record, or only how each game ended and how long it lasted.
EVIDENCE_LEVELS = ('full', 'outcomes')


def blocking(issue, gate='strict'):
    if gate == 'high_only':
        return issue['severity'] in ('critical', 'high')
    return (issue['blocking'] or issue['category'] in ('correctness', 'plan')
            or issue['severity'] in ('critical', 'high', 'medium'))


def call_protocol(inputs):
    """The frozen round protocol a call was prepared under (strategy_context.json), or {}."""
    path = Path(inputs) / 'strategy_context.json'
    return (read(path).get('protocol') or {}) if path.exists() else {}


def historical_resolutions(inputs):
    """Previously closed IDs in frozen history may be reaffirmed by a Critic."""
    path = Path(inputs) / 'previous_attempts.json'
    pending = [read(path)] if path.exists() else []
    resolved = set()
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            if value.get('agent_name') == 'critic_agent' and value.get('verdict') in ('approve', 'revise', 'reject'):
                for item in value.get('resolved_issues', []):
                    if isinstance(item, dict) and isinstance(item.get('id'), str) and item.get('evidence'):
                        resolved.add(item['id'])
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    return resolved


def review_issue_context(inputs):
    """Expose the validator's registered IDs without turning history labels into issues."""
    inputs = Path(inputs)
    previous_path = inputs / 'prior_review/review.json'
    previous = read(previous_path) if previous_path.exists() else {}
    current = {item['id'] for item in previous.get('issues', [])}
    resolved = historical_resolutions(inputs) | {item['id'] for item in previous.get('resolved_issues', [])}
    allowed = current | resolved
    annotations = []
    for relative, field in (
            ('postmortem/postmortem.json', 'prior_issue_resolution'),
            ('planner/plan.json', 'prior_review_resolution'),
            ('previous_plan/plan.json', 'prior_review_resolution'),
            ('evidence/compared_plan.json', 'prior_review_resolution')):
        path = inputs / relative
        if path.exists():
            for item in read(path).get(field, []):
                if isinstance(item, dict) and isinstance(item.get('id'), str) and item['id'] not in allowed:
                    annotations.append({'id': item['id'], 'source': relative, 'field': field})
    return {'allowed_resolution_ids': sorted(allowed), 'prior_open_issue_ids': sorted(current),
            'previously_resolved_issue_ids': sorted(resolved), 'unregistered_history_labels': annotations,
            'rule': 'Only allowed_resolution_ids may appear in resolved_issues. Preserve unregistered history '
                    'labels and their evidence in historical_notes, never as issue closures. New concrete '
                    'defects belong in issues with fresh IDs. This context does not resolve any open issue.'}


def review_route(review, previous=None, *, historical_resolved=(), gate='strict'):
    require(review.get('verdict') in ('approve', 'revise', 'reject'), 'Invalid critic verdict')
    require(type(review.get('plan_alignment')) is bool, 'plan_alignment must be bool')
    require(isinstance(review.get('checks'), list) and review['checks'], 'Critic checks required')
    require(isinstance(review.get('issues'), list), 'Critic issues required')
    require(isinstance(review.get('resolved_issues'), list), 'Explicit issue closure required')
    seen = set()
    for issue in review['issues']:
        require(isinstance(issue, dict), 'Issue must be an object')
        for key in ('id', 'location', 'explanation'):
            nonempty(issue.get(key), 'issue.' + key)
        # location and explanation already carry the evidence when a model omits this field.
        if issue.get('evidence') is not None:
            evidence_text(issue['evidence'], 'issue.evidence')
        require(issue['id'] not in seen, 'Duplicate issue ID')
        seen.add(issue['id'])
        require(issue.get('severity') in ('critical', 'high', 'medium', 'low'), 'Invalid issue severity')
        require(issue.get('category') in ('correctness', 'plan', 'risk', 'style'), 'Invalid issue category')
        require(issue.get('owner') in ('coding_agent', 'planner_agent'), 'Invalid repair owner')
        require(type(issue.get('blocking')) is bool, 'blocking must be bool')
    old = {x['id']: x for x in (previous or {}).get('issues', [])}
    previously_closed = {x['id'] for x in (previous or {}).get('resolved_issues', [])}
    closed = set()
    for resolution in review['resolved_issues']:
        require(isinstance(resolution, dict)
                and resolution.get('id') in set(old) | previously_closed | set(historical_resolved),
                'Unknown resolved issue')
        require(resolution['id'] not in seen | closed, 'Issue cannot be both open and resolved')
        evidence_text(resolution.get('evidence'), 'Resolution evidence')
        closed.add(resolution['id'])
    require(set(old) <= seen | closed, 'Previously reported issues disappeared without a resolution')
    # Renaming/downgrading a known defect does not make it nonblocking.
    for issue in review['issues']:
        if issue['id'] in old and blocking(old[issue['id']], gate):
            require(blocking(issue, gate), 'Unresolved blocker was downgraded')
    if review['verdict'] == 'reject':
        return 'stop'
    blockers = [issue for issue in review['issues'] if blocking(issue, gate)]
    if any(issue['owner'] == 'planner_agent' or issue['category'] == 'plan' for issue in blockers):
        return 'planner_agent'
    if blockers or review['plan_alignment'] is False:
        return 'coding_agent'
    require(review['verdict'] == 'approve', 'revise requires an actionable blocking issue')
    return 'admit'


def executable_structure(path):
    """Ignore formatting/comments/docstrings, not executable Python statements."""
    tree = ast.parse(Path(path).read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                node.body = node.body[1:]
    return ast.dump(tree, include_attributes=False)


def tree_structure(node):
    # Node IDs label traces; renaming them does not change tree execution.
    return {key: [tree_structure(child) for child in value] if key == 'children' else value
            for key, value in node.items() if key != 'id'}


def mechanical(output, parent, candidate_id, evaluated=None):
    """``evaluated`` maps version IDs to policy directories already played (the previous round's compared
    policies); a candidate whose executable code and tree equal one of them is not a new candidate."""
    candidate = PolicyInstance.from_directory(output)
    baseline = PolicyInstance.from_directory(parent)
    require(candidate.name == candidate_id, 'Candidate root name differs from request')
    require(set(baseline.unit_types) <= set(candidate.unit_types), 'Parent UNIT_TYPES must be retained')
    code_changed = executable_structure(Path(output) / 'policy.py') != executable_structure(Path(parent) / 'policy.py')
    tree_changed = tree_structure(candidate.root['root']) != tree_structure(baseline.root['root'])
    require(code_changed or tree_changed,
            'No executable policy change; renaming/reformatting is not a candidate. '
            'Return needs_repair with the implementation gap or request a Planner decision')
    code = executable_structure(Path(output) / 'policy.py')
    tree = tree_structure(candidate.root['root'])
    for version, directory in sorted((evaluated or {}).items()):
        # 2026-12-01: frontier-no-postmortem-zerg-3 was a byte copy of the retained zerg-2 under a new name and
        # spent a whole generation replaying identical games.
        require(code != executable_structure(Path(directory) / 'policy.py')
                or tree != tree_structure(PolicyInstance.from_directory(directory).root['root']),
                f'Executable policy and tree equal the already evaluated {version}; a renamed copy is not a '
                'candidate. Return needs_repair with the implementation gap or request a Planner decision')
    delta = sum(len((Path(output) / f).read_text(encoding='utf-8').splitlines())
                - len((Path(parent) / f).read_text(encoding='utf-8').splitlines())
                for f in ('policy.py', 'root.json'))
    return {'passed': True, 'identity': candidate.identity, 'net_added_lines': delta,
            'code_structure_changed': code_changed, 'tree_structure_changed': tree_changed,
            'scope': 'Static structure and initial-state checks; changes do not prove changed behavior or stronger play'}


def next_issue_id(base, previous=None):
    """Fresh recovery rounds can reuse revision numbers, but never issue IDs."""
    previous = previous or {}
    used = {item['id'] for item in [*previous.get('issues', []), *previous.get('resolved_issues', [])]}
    candidate, suffix = base, 2
    while candidate in used:
        candidate, suffix = f'{base}-{suffix}', suffix + 1
    return candidate


def implementation_review(proposal, revision, proposal_sha256, previous=None):
    """Route a failed implementation without disguising it as a Critic verdict."""
    require(proposal.get('decision') in ('needs_repair', 'no_change'), 'Expected an undelivered implementation')
    owner = proposal.get('repair_owner', 'coding_agent')
    require(owner in ('coding_agent', 'planner_agent'), 'Invalid implementation repair owner')
    evidence = ['Coder decision: ' + proposal['decision']]
    evidence.extend(item for item in proposal.get('unresolved_limitations', [])
                    if isinstance(item, str) and item.strip())
    evidence.extend(json.dumps(check, ensure_ascii=False) for check in proposal.get('offline_checks', [])
                    if isinstance(check, dict) and check.get('status') in ('fail', 'failed', 'error'))
    issue = {'id': next_issue_id(f'implementation-r{revision}', previous), 'severity': 'high',
             'category': 'plan' if owner == 'planner_agent' else 'correctness',
             'owner': owner, 'blocking': True, 'location': 'proposal.json',
             'explanation': proposal.get('repair_reason') or
                 'The active plan has no delivered implementation. Repair the reported failures; a Coder no_change is not a strategic stop decision.',
             'evidence': evidence}
    previous = previous or {}
    return {'agent_name': 'implementation_checker', 'verdict': 'revise', 'plan_alignment': False,
            'proposal_sha256': proposal_sha256, 'revision': revision,
            'checks': [{'decision': proposal['decision'], 'delivered_candidate': False}],
            'issues': [*previous.get('issues', []), issue],
            'resolved_issues': previous.get('resolved_issues', [])}


def validate_postmortem(report, inputs, *, owner=None):
    permitted = (owner,) if owner else ('planner_agent', 'critic_agent')
    require(report.get('agent_name') in permitted,
            'Postmortem author does not match its assigned role')
    require(isinstance(report.get('findings'), list) and report['findings'], 'Evidence-backed findings required')
    index = read(Path(inputs) / 'evidence/index.json')
    matches = {m['match_id']: m for m in index['matches']}
    indexed_files = {f['path']: f for match in matches.values() for f in match['files']}
    verified_files = set()
    require(set(report.get('covered_match_ids', [])) == set(matches), 'Postmortem must account for every game')
    require({f.get('match_id') for f in report['findings']} == set(matches),
            'Every game needs its own finding, including unavailable evidence')
    for finding in report['findings']:
        for field in ('cause', 'observed_effect', 'uncertainty'):
            nonempty(finding.get(field), 'finding.' + field)
        require(finding.get('match_id') in matches, 'Unknown finding match')
        match = matches[finding['match_id']]
        refs = finding.get('evidence_refs')
        require(isinstance(refs, list) and refs, 'Finding needs trace or failed-launch evidence')
        own_files = {f['path'] for f in match['files']}
        require(any(ref.get('path') in own_files for ref in refs), 'Finding needs evidence from its own match')
        if match['classification'] in ('normal', 'late_terminal', 'game_time_limit'):
            require(any(ref.get('path') in own_files and
                        ref.get('path', '').endswith(('/policy-player-1.jsonl', '/policy-player-2.jsonl', '/policy-player-1.jsonl.gz',
                                                      '/policy-player-2.jsonl.gz', '/clips.json',
                                                      '/clips-player-1.json', '/clips-player-2.json',
                                                      '/replay.jsonl', '/digest.md')) for ref in refs),
                    'Audited gameplay findings must cite policy trace or replay evidence')
        for ref in refs:
            # Paired comparisons may cite additional games in this frozen batch,
            # while each finding still requires evidence from its named match.
            expected = indexed_files
            require(ref.get('path') in expected, 'Evidence reference is outside the frozen match index')
            require(ref.get('sha256') == expected[ref['path']]['sha256'], 'Wrong evidence SHA')
            path = inside(inputs, ref['path'])
            if ref['path'] not in verified_files:
                require(sha(path) == ref['sha256'], 'Evidence changed after freeze')
                verified_files.add(ref['path'])
            require(type(ref.get('line_start')) is int and type(ref.get('line_end')) is int
                    and 1 <= ref['line_start'] <= ref['line_end'] <= expected[ref['path']]['lines'],
                    'Evidence line range is invalid')


def _validate_plan(result, task, output, inputs, required):
    require(result.get('decision') in ('plan', 'no_change'), 'Invalid planner decision')
    for key in ('evidence', 'hypothesis', 'changes', 'measurable_predictions', 'regression_risks', 'boundaries'):
        require(key in result, 'Missing plan field: ' + key)
    nonempty(result['hypothesis'], 'plan.hypothesis')
    if result['decision'] == 'plan':
        for key in ('evidence', 'changes', 'measurable_predictions'):
            require(isinstance(result[key], list) and result[key], 'plan.' + key + ' must be a nonempty list')
            require(all((isinstance(item, str) and item.strip()) or (isinstance(item, dict) and item)
                        for item in result[key]), 'plan.' + key + ' contains an empty entry')
        validate_criteria(result.get('success_criteria'))
        priorities = result.get('priorities')
        require(isinstance(priorities, list) and 2 <= len(priorities) <= 5, 'Rank 2..5 candidate problems in priorities')
        for priority in priorities:
            for key in ('id', 'problem', 'reason'):
                nonempty(priority.get(key), 'priority.' + key)
            # The level is the first word; models often append a short justification ("High: ...").
            require(level(priority.get('expected_win_impact')) in ('high', 'medium', 'low'), 'Invalid win impact')
            require(level(priority.get('confidence')) in ('high', 'medium', 'low'), 'Invalid priority confidence')
            require(isinstance(priority.get('evidence'), list) and priority['evidence'], 'Priority needs evidence')
        require(len({p['id'] for p in priorities}) == len(priorities), 'Duplicate priority ID')
        require(result.get('selected_priority') == priorities[0]['id'], 'Select the first ranked priority')
        nonempty(result.get('selection_reason'), 'plan.selection_reason')
        if current_contract(inputs):
            validate_strategy(result, inputs)
    if task == 'postmortem':
        required.add('postmortem.json')
        validate_postmortem(read(Path(output) / 'postmortem.json'), inputs)


def _validate_proposal(result, output, inputs, actual, required, optional, plan=None):
    require(result.get('decision') in ('candidate', 'needs_repair', 'no_change'), 'Invalid coder decision')
    for key in ('evidence', 'primary_hypothesis', 'predicted_observable_change',
                'possible_regressions', 'offline_checks', 'changed_files'):
        require(key in result, 'Missing proposal field: ' + key)
    if result['decision'] == 'candidate':
        required |= {'policy.py', 'root.json'}
        if current_contract(inputs):
            validate_implementation(result, inputs, plan=plan)
    else:
        # Keep unaccepted drafts available for repair, even when they cannot load.
        require(('policy.py' in actual) == ('root.json' in actual), 'Preserve both draft policy files together')
        optional |= {'policy.py', 'root.json'}
        if result['decision'] == 'needs_repair':
            require(result.get('repair_owner') in ('coding_agent', 'planner_agent'), 'Invalid implementation repair owner')
            nonempty(result.get('repair_reason'), 'proposal.repair_reason')
            require(isinstance(result.get('offline_checks'), list) and result['offline_checks'],
                    'Failed implementation needs actual checks or an explicit unrun check')
    optional.add('static_validation.json')
    if 'static_validation.json' in actual:
        require(isinstance(read(Path(output) / 'static_validation.json'), dict), 'Validation must be an object')


def validate_output(role, task, output, inputs, *, previous=None):
    actual = set(inventory(output))
    required, optional = set(COMMON), set()
    if role == 'solo_agent':
        # One call writes both handoffs: plan.json is checked as Planner's, proposal.json as Coding's.
        result = read(Path(output) / 'plan.json')
        require(result.get('agent_name') == role, 'Output agent identity mismatch')
        required.add('plan.json')
        _validate_plan(result, task, output, inputs, required)
        if result['decision'] == 'plan':
            plan, result = result, read(Path(output) / 'proposal.json')
            require(result.get('agent_name') == role, 'Output agent identity mismatch')
            required.add('proposal.json')
            _validate_proposal(result, output, inputs, actual, required, optional, plan=plan)
    else:
        document = ('postmortem.json' if role == 'critic_agent' and task == 'postmortem' else
                    {'planner_agent': 'plan.json', 'coding_agent': 'proposal.json', 'critic_agent': 'review.json'}[role])
        result = read(Path(output) / document)
        require(result.get('agent_name') == role, 'Output agent identity mismatch')
        required.add(document)
        if role == 'planner_agent':
            _validate_plan(result, task, output, inputs, required)
        elif role == 'coding_agent':
            _validate_proposal(result, output, inputs, actual, required, optional)
        elif task == 'postmortem':
            validate_postmortem(result, inputs, owner='critic_agent')
            validate_analysis(result)
        else:
            review_route(result, previous, historical_resolved=historical_resolutions(inputs),
                         gate=call_protocol(inputs).get('review_gate', 'strict'))
    # Extra files are the role's own scratch work (notes, probe output); only the required ones are read.
    require(required <= actual, 'Missing role output: ' + ', '.join(sorted(required - actual)))
    require(isinstance(read(Path(output) / 'tool_journal.json'), (list, dict)), 'Tool journal must be JSON')
    return result
