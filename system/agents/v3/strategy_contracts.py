"""Game-specific handoffs: complete strategy, implementation coverage, and replay analysis."""
from pathlib import Path

from .storage import read, require

STRATEGY_CONTRACT = 'sc2-strategy-v1'
PHASES = ('opening', 'early_game', 'mid_game', 'late_game', 'end_game')
STRATEGY_AREAS = ('economy_and_expansion', 'construction', 'technology', 'army_composition',
                  'scouting', 'micro', 'abilities', 'adaptation')
ANALYSIS_AREAS = ('macro', 'micro', 'opponent_strategy', 'robustness')


def text(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + ' must be nonempty text')


def entries(value, label, *, allow_empty=False, lenient=False):
    if lenient and allow_empty and value is None:
        return  # protocol.lenient_empty_lists: null where an optional list may be empty means "none"
    require(isinstance(value, list) and (allow_empty or value), label + ' must be a list')
    require(all((isinstance(item, str) and item.strip()) or (isinstance(item, dict) and item)
                for item in value), label + ' contains an empty entry')


def current_contract(inputs):
    path = Path(inputs) / 'strategy_context.json'
    return path.exists() and read(path).get('strategy_contract') == STRATEGY_CONTRACT


def validate_strategy(plan, inputs):
    context = Path(inputs) / 'strategy_context.json'
    lenient = bool(((read(context).get('protocol') or {}) if context.exists() else {}).get('lenient_empty_lists'))
    strategy = plan.get('strategy')
    require(isinstance(strategy, dict), 'A complete SC2 strategy is required')
    text(strategy.get('win_condition'), 'strategy.win_condition')
    order = strategy.get('build_order')
    require(isinstance(order, list) and order, 'strategy.build_order is required')
    for step in order:
        require(isinstance(step, dict), 'Build order steps must be objects')
        for key in ('id', 'trigger', 'action', 'completion', 'recovery'):
            text(step.get(key), 'build_order.' + key)
        entries(step.get('prerequisites'), 'build_order.prerequisites', allow_empty=True, lenient=lenient)
    require(len({step['id'] for step in order}) == len(order), 'Duplicate build order step')
    for area in STRATEGY_AREAS:
        entries(strategy.get(area), 'strategy.' + area)
    phases = strategy.get('phases')
    require(isinstance(phases, list) and all(isinstance(p, dict) for p in phases), 'strategy.phases required')
    require([p.get('phase') for p in phases] == list(PHASES), 'Cover opening, early, mid, late and end game in order')
    for phase in phases:
        for key in ('entry', 'objective', 'transition', 'fallback'):
            text(phase.get(key), 'phase.' + key)
        entries(phase.get('priorities'), 'phase.priorities')
    entries(strategy.get('capability_gaps'), 'strategy.capability_gaps', allow_empty=True, lenient=lenient)
    changes = plan['changes']
    require(all(isinstance(item, dict) and isinstance(item.get('id'), str) and item['id'].strip()
                for item in changes), 'Each strategy change needs an ID')
    change_ids = {item['id'] for item in changes}
    require(len(change_ids) == len(changes), 'Duplicate strategy change ID')

    analysis = Path(inputs) / 'postmortem/postmortem.json'
    recommendations = read(analysis).get('recommendations', []) if analysis.exists() else []
    expected = {r['id'] for r in recommendations}
    responses = plan.get('feedback_response')
    require(isinstance(responses, list) and all(isinstance(r, dict) for r in responses), 'feedback_response required')
    require(len(responses) == len(expected) and {r.get('recommendation_id') for r in responses} == expected,
            'Account for every Critic recommendation exactly once')
    for response in responses:
        require(response.get('disposition') in ('implement', 'defer', 'reject'), 'Invalid feedback disposition')
        text(response.get('reason'), 'feedback_response.reason')
        ids = response.get('change_ids')
        require(isinstance(ids, list) and all(isinstance(i, str) and i in change_ids for i in ids),
                'Feedback must reference actual plan changes')
        if response['disposition'] == 'implement':
            require(ids, 'An implemented recommendation needs a change ID')


def validate_analysis(report):
    for area in ANALYSIS_AREAS:
        entries(report.get(area), 'postmortem.' + area)
    findings = report['findings']
    for finding in findings:
        text(finding.get('id'), 'finding.id')
    finding_ids = {finding['id'] for finding in findings}
    require(len(finding_ids) == len(findings), 'Duplicate finding ID')
    recommendations = report.get('recommendations')
    require(isinstance(recommendations, list), 'Critic recommendations required')
    seen = set()
    for recommendation in recommendations:
        require(isinstance(recommendation, dict), 'Recommendation must be an object')
        for key in ('id', 'change', 'expected_effect', 'validation'):
            text(recommendation.get(key), 'recommendation.' + key)
        require(recommendation['id'] not in seen, 'Duplicate recommendation ID')
        seen.add(recommendation['id'])
        require(recommendation.get('owner') in ('planner_agent', 'coding_agent'), 'Invalid recommendation owner')
        refs = recommendation.get('finding_ids')
        require(isinstance(refs, list) and refs and all(isinstance(i, str) and i in finding_ids for i in refs),
                'Recommendations need actual finding IDs')


def validate_implementation(proposal, inputs, plan=None):
    # A solo_agent maps its own plan; Coding maps Planner's handed-over plan.
    plan = plan if plan is not None else read(Path(inputs) / 'planner/plan.json')
    changes = plan['changes']
    # Recovered historical plans may predate structured change IDs.
    expected = {c['id'] for c in changes if isinstance(c, dict) and 'id' in c}
    mapping = proposal.get('implementation_map')
    require(isinstance(mapping, list) and all(isinstance(m, dict) for m in mapping), 'implementation_map required')
    require(len(mapping) == len(expected) and {m.get('change_id') for m in mapping} == expected,
            'Every plan change must map to code and checks')
    for entry in mapping:
        entries(entry.get('functions'), 'implementation.functions')
        entries(entry.get('checks'), 'implementation.checks')
    entries(proposal.get('offline_checks'), 'proposal.offline_checks')
