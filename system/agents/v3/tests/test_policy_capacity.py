"""Policies run without size caps, and the state is an ordinary in-memory object."""
import ast
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agents.v3.contracts import PolicyInstance
from sc2_zvz.code_policy import PolicyError


def policy(body="    state['ticks'] = state.get('ticks', 0) + 1\n", padding=0):
    source = ("POLICY_API_VERSION = 1\nUNIT_TYPES = [104]\n"
              + 'PADDING = [' + ','.join(['0'] * padding) + ']\n'
              + "def initial_state():\n    return {}\n"
              + "def act(obs, state):\n" + body
              + "    return {'status': 'SUCCESS', 'state': state, 'intents': []}\n"
              + "CONDITIONS = {}\nACTIONS = {'act': act}\n")
    root = {'schema_version': 1, 'name': 'capacity-fixture',
            'root': {'id': 'act', 'type': 'action', 'function': 'act'}}
    return source.encode(), json.dumps(root).encode()


class PolicyCapacityTests(unittest.TestCase):
    def test_policy_above_former_ast_cap_loads_and_runs(self):
        source, root = policy(padding=30000)
        self.assertGreater(sum(1 for _ in ast.walk(ast.parse(source))), 24000)
        instance = PolicyInstance.from_bytes(source, root)
        instance.tick({})
        instance.tick({})
        self.assertEqual(instance.state['ticks'], 2)

    def test_large_source_and_root_load_from_disk_without_truncation(self):
        source, root = policy()
        source += b'\n#' + b'x' * 150000
        document = json.loads(root)
        document['name'] = 'capacity-' + 'a' * 70000
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'policy.py').write_bytes(source)
            (path / 'root.json').write_text(json.dumps(document), encoding='utf-8')
            instance = PolicyInstance.from_directory(path)
            self.assertEqual(instance.name, document['name'])
            instance.tick({})
            self.assertEqual(instance.state['ticks'], 1)

    def test_state_is_the_same_object_from_tick_to_tick(self):
        source, root = policy("    state.setdefault('seen', []).append(obs['game_loop'])\n"
                              "    state['pair'] = (1, 2)\n    state[7] = 'int key'\n")
        instance = PolicyInstance.from_bytes(source, root)
        instance.tick({'game_loop': 0})
        kept = instance.state
        result = instance.tick({'game_loop': 8})
        self.assertIs(instance.state, kept)
        self.assertEqual(kept, {'seen': [0, 8], 'pair': (1, 2), 7: 'int key'})
        self.assertEqual((result['tick'], result['game_loop']), (1, 8))
        self.assertNotIn('state_after', result)

    def test_long_finite_loop_runs_without_installing_an_instruction_counter(self):
        source, root = policy("    for i in range(250001):\n        state['i'] = i\n")
        with patch('sys.settrace', side_effect=AssertionError('Policy runtime must not install a line budget')):
            instance = PolicyInstance.from_bytes(source, root)
            instance.tick({})
            self.assertEqual(instance.state['i'], 250000)

    def test_more_than_256_intents_are_all_emitted_in_order(self):
        source, root = policy()
        source = source.replace(b"'intents': []", b"'intents': [{'kind': 'move', 'unit_tag': i + 1, 'target': {'kind': 'point', 'x': 0, 'y': 0}} for i in range(512)]")
        result = PolicyInstance.from_bytes(source, root).tick({})
        self.assertEqual([row['intent']['unit_tag'] for row in result['emitted_intents']], list(range(1, 513)))

    def test_large_deep_tree_executes_every_leaf(self):
        source, root = policy()
        document = json.loads(root)
        node = {'id': 'parallel', 'type': 'parallel', 'children': [
            {'id': f'leaf-{i}', 'type': 'action', 'function': 'act'} for i in range(160)]}
        for i in range(40):
            node = {'id': f'parent-{i}', 'type': 'sequence', 'children': [node]}
        document['root'] = node
        instance = PolicyInstance.from_bytes(source, json.dumps(document).encode())
        result = instance.tick({})
        self.assertEqual(instance.state['ticks'], 160)
        self.assertEqual(len(result['visited']), 201)

    def test_metadata_and_integer_values_have_no_artificial_capacity_caps(self):
        source, root = policy("    state['value'] = " + str(2 ** 128) + '\n')
        source = source.replace(b'UNIT_TYPES = [104]', ('UNIT_TYPES = ' + repr(list(range(1, 601)))).encode())
        instance = PolicyInstance.from_bytes(source, root)
        self.assertEqual(len(instance.unit_types), 600)
        instance.tick({})
        self.assertEqual(instance.state['value'], 2 ** 128)

    def test_a_leaf_exception_propagates(self):
        source, root = policy("    return obs['missing']\n")
        with self.assertRaises(KeyError):
            PolicyInstance.from_bytes(source, root).tick({})

    def test_invalid_intent_fails_the_tick(self):
        source, root = policy()
        source = source.replace(b"'intents': []", b"'intents': [{'kind': 'unknown', 'unit_tag': 1}]")
        instance = PolicyInstance.from_bytes(source, root)
        with self.assertRaisesRegex(PolicyError, 'Unknown intent'):
            instance.tick({})
        self.assertEqual(instance.ticks, 0)


if __name__ == '__main__':
    unittest.main()
