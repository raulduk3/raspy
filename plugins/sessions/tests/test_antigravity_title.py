"""The Antigravity hook and `ai-title name` set the title of a conversation through the local service."""
import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / 'hooks/antigravity-session-title.py'
sys.path.insert(0, str(ROOT / 'lib'))
from raspy_sessions import antigravity_control as control, naming  # noqa: E402

TOKEN = 'test-token'


class Service(http.server.ThreadingHTTPServer):
    """A stand-in for the conversation service: it keeps titles and records each call."""

    def __init__(self, titles=None, metadata=None):
        super().__init__(('localhost', 0), Handler)
        self.titles, self.metadata, self.calls = dict(titles or {}), dict(metadata or {}), []
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def address(self):
        return f'localhost:{self.server_address[1]}'


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        method = self.path.rsplit('/', 1)[-1]
        self.server.calls.append((self.path, dict(self.headers), body))
        key = body.get('conversationId')
        if self.headers.get('x-antigravity-csrf-token') != TOKEN or self.headers.get('Connect-Protocol-Version') != '1':
            self.send_response(403)
            self.end_headers()
            return
        if method == 'UpdateConversation':
            self.server.titles[key] = body['annotations']['title']
        answer = json.dumps({'id': key, 'metadata': self.server.metadata.get(key, {'createTime': '2026-11-06T10:00:00Z'}),
                             'annotations': {'title': self.server.titles.get(key, '')},
                             'state': {'summary': 'An automatic summary'}}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, *args):
        pass


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('RASPY_SESSION_', 'ANTIGRAVITY_', 'RASPY_TITLE_'))}
    env.update(dict({'RASPY_TITLE_FIELDS': 'full', 'LOGNAME': 'owner', 'USER': 'owner'}, **extra))
    return env


def hook(data, **env):
    done = subprocess.run([sys.executable, str(HOOK)], input=data if isinstance(data, str) else json.dumps(data),
                          capture_output=True, text=True, env=clean_env(**env), timeout=20)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def turn(text, **extra):
    return dict({'hookEventName': 'PreInvocation', 'invocationNum': 0, 'initialNumSteps': 1, 'conversationId': 'c1',
                 'workspacePaths': [str(ROOT)], 'cwd': str(ROOT), 'modelName': 'Gemini-3-Pro', 'lastUserInput': text},
                **extra)


class AntigravityTitle(unittest.TestCase):
    def service(self, **given):
        made = Service(**given)
        self.addCleanup(made.server_close)
        self.addCleanup(made.shutdown)
        return made

    def env(self, service):
        return {'ANTIGRAVITY_LS_ADDRESS': service.address, 'ANTIGRAVITY_CSRF_TOKEN': TOKEN}

    def test_the_first_turn_gives_a_new_conversation_a_title_from_the_prompt(self):
        service = self.service()
        self.assertEqual(hook(turn('Fix the login bug of the portal'), **self.env(service)), {})
        fields = naming.parse(service.titles['c1'])
        self.assertEqual((fields['client'], fields['model'], fields['type'], fields['who'], fields['date']),
                         ('antigravity', 'gemini-3-pro', 'interactive', 'owner', '2026-11-06'))
        self.assertEqual((fields['purpose'], fields['description']), ('fix', 'Fix the login bug of the portal'))
        self.assertEqual(naming.problems(service.titles['c1']), [])
        self.assertEqual([path.rsplit('/', 1)[-1] for path, _, _ in service.calls], ['GetConversation', 'UpdateConversation'])
        self.assertTrue(all(path.startswith('/product.v1.ConversationService/') for path, _, _ in service.calls))

    def test_no_provider_is_assumed_and_auto_is_no_model(self):
        service = self.service()
        hook(turn('Fix the login bug', modelName='auto'), **self.env(service))
        self.assertIsNone(naming.parse(service.titles['c1'])['model'])
        hook(turn('Fix the login bug', conversationId='c2', modelName='some-model'), RASPY_SESSION_PROVIDER='acme',
             **self.env(service))
        self.assertEqual(naming.parse(service.titles['c2'])['model'], 'acme/some-model')

    def test_a_title_that_conforms_stays_and_a_middle_part_gets_the_fields(self):
        good = naming.format_title('fix(ui): Keep me', client='antigravity', who='owner', model='m')
        service = self.service(titles={'c1': good, 'c2': 'docs(readme): Describe the install steps', 'c3': 'My own name'})
        for key in ('c1', 'c2', 'c3'):
            hook(turn('Something else', conversationId=key), **self.env(service))
        self.assertEqual(service.titles['c1'], good)
        self.assertEqual(naming.parse(service.titles['c2'])['what'], 'docs(readme): Describe the install steps')
        self.assertEqual(naming.parse(service.titles['c3'])['description'], 'My own name')

    def test_a_conversation_with_a_parent_has_the_type_subagent(self):
        service = self.service(metadata={'c1': {'parentConversationId': 'p1', 'createTime': '2026-11-07T01:00:00Z'}})
        hook(turn('Review the diff'), **self.env(service))
        self.assertEqual(naming.parse(service.titles['c1'])['type'], 'subagent')

    def test_only_the_first_model_call_of_a_turn_and_the_known_events_act(self):
        service = self.service()
        self.assertEqual(hook(turn('Fix the login bug', invocationNum=2), **self.env(service)), {})
        self.assertEqual(hook(turn('Fix the login bug', hookEventName='Stop'), **self.env(service)), {})
        self.assertEqual(hook(turn('Fix the login bug', hookEventName='SessionStart'), **self.env(service)), {})
        self.assertEqual(service.calls, [])

    def test_the_title_follows_the_field_setting(self):
        service = self.service()
        hook(turn('Fix the login bug'), RASPY_TITLE_FIELDS='short', **self.env(service))
        self.assertRegex(service.titles['c1'], r'^\[[^\]/]+\] fix\([a-z-]+\): Fix the login bug$')

    def test_with_no_service_address_the_start_tells_the_model_the_command(self):
        out = hook({'hookEventName': 'SessionStart', 'conversationId': 'c1'})
        self.assertEqual(list(out), ['injectSteps'])                 # the client refuses each unknown key
        message = out['injectSteps'][0]['systemMessage']['systemMessage']
        self.assertIn(str(ROOT / 'bin/ai-title') + ' name', message)
        self.assertEqual(hook(turn('Fix the login bug')), {})        # no address: a turn gets no message

    def test_a_failure_prints_an_empty_object_and_exits_zero(self):
        for bad in ('', 'not json', '[]'):
            self.assertEqual(hook(bad), {})
        service = self.service()
        self.assertEqual(hook(turn('Fix the login bug'), ANTIGRAVITY_LS_ADDRESS=service.address,
                              ANTIGRAVITY_CSRF_TOKEN='wrong'), {})
        self.assertEqual(service.titles, {})

    def test_only_an_address_of_this_computer_is_used(self):
        self.assertIsNone(control.server({'ANTIGRAVITY_LS_ADDRESS': 'example.com:80'}))
        self.assertIsNone(control.server({'ANTIGRAVITY_LS_ADDRESS': 'localhost:80/x'}))
        self.assertIsNone(control.server({}))
        self.assertEqual(control.server({'ANTIGRAVITY_LS_ADDRESS': 'localhost:5387', 'ANTIGRAVITY_CSRF_TOKEN': 't'}),
                         ('localhost:5387', 't'))
        self.assertIsNotNone(control.server({'ANTIGRAVITY_LS_ADDRESS': '[::1]:5387'}))


class NameCommand(unittest.TestCase):
    def name(self, what, *more, **env):
        return subprocess.run([str(ROOT / 'bin/ai-title'), 'name', what, *more], capture_output=True, text=True,
                              env=clean_env(**env), cwd=str(ROOT), timeout=20)

    def test_the_command_sets_the_title_of_the_conversation_of_the_shell(self):
        service = Service()
        self.addCleanup(service.server_close)
        self.addCleanup(service.shutdown)
        env = {'ANTIGRAVITY_LS_ADDRESS': service.address, 'ANTIGRAVITY_CSRF_TOKEN': TOKEN, 'ANTIGRAVITY_CONVERSATION_ID': 'c9'}
        done = self.name('fix(ui): Align the photo captions #12', **env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), service.titles['c9'])
        fields = naming.parse(service.titles['c9'])
        self.assertEqual((fields['what'], fields['client'], fields['model']),
                         ('fix(ui): Align the photo captions #12', 'antigravity', None))
        bad = self.name('fixing things', **env)
        self.assertEqual(bad.returncode, 1)
        self.assertIn('purpose(area)', bad.stderr)
        self.assertEqual(len(service.titles), 1)

    def test_a_shell_of_no_conversation_gets_one_clear_line(self):
        done = self.name('fix(ui): Align the photo captions')
        self.assertEqual(done.returncode, 1)
        self.assertIn('not a shell of an Antigravity conversation', done.stderr)
        self.assertEqual(len(done.stderr.strip().splitlines()), 1)


if __name__ == '__main__':
    unittest.main()
