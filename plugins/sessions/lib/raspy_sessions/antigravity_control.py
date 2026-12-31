"""Read and set the title of an Antigravity conversation.

Antigravity gives the address of its local conversation service in the environment
(ANTIGRAVITY_LS_ADDRESS, ANTIGRAVITY_CSRF_TOKEN, ANTIGRAVITY_CONVERSATION_ID). The service takes JSON
over HTTP: GetConversation gives `annotations.title`, UpdateConversation sets it. This is the same
record that the command `/rename` of the client changes. Only an address of this computer is used.
"""
import ipaddress
import json
import os
import urllib.request

from raspy_sessions import naming

CLIENT = 'antigravity'
SERVICE = 'product.v1.ConversationService'
TIMEOUT = 3


def server(env=None):
    """(address, token) of the conversation service, or None when the environment gives no local address."""
    env = os.environ if env is None else env
    address = str(env.get('ANTIGRAVITY_LS_ADDRESS') or '').strip()
    host = address.rsplit(':', 1)[0].strip('[]')
    if not address or '/' in address:
        return None
    try:
        local = host == 'localhost' or ipaddress.ip_address(host).is_loopback
    except ValueError:
        local = False
    return (address, str(env.get('ANTIGRAVITY_CSRF_TOKEN') or '')) if local else None


def call(method, body, where):
    address, token = where
    request = urllib.request.Request(
        f'http://{address}/{SERVICE}/{method}', data=json.dumps(body).encode(), method='POST',
        headers={'Content-Type': 'application/json', 'Connect-Protocol-Version': '1',
                 'x-antigravity-csrf-token': token})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))     # a local service: no proxy
    with opener.open(request, timeout=TIMEOUT) as answer:
        found = json.loads(answer.read().decode() or '{}')
    return found if isinstance(found, dict) else {}


def conversation(conversation_id, where):
    return call('GetConversation', {'conversationId': conversation_id}, where)


def title_of(record):
    annotations = record.get('annotations')
    return str(annotations.get('title') or '').strip() if isinstance(annotations, dict) else ''


def set_title(conversation_id, title, where):
    return call('UpdateConversation', {'conversationId': conversation_id, 'annotations': {'title': title}}, where)


def model_of(name):
    """The model that the client reports, or None. `auto` names no model."""
    name = str(name or '').strip()
    return None if name.lower() in ('', 'auto') else name.lower()


def title_for(what, record=None, cwd=None, model=None, who=None):
    """The title of a conversation. The provider comes only from RASPY_SESSION_PROVIDER: none is assumed."""
    metadata = record.get('metadata') if isinstance(record, dict) and isinstance(record.get('metadata'), dict) else {}
    kind = 'subagent' if metadata.get('parentConversationId') else None
    created = str(metadata.get('createTime') or '')[:10]
    return naming.format_title(what, client=CLIENT, cwd=cwd, who=who, model=model_of(model), kind=kind,
                               date=created if len(created) == 10 else None)


def choose_what(current, prompt):
    """(what, who) for a conversation with this title and this last prompt, or None when the title stays."""
    if current and not naming.problems(current):
        return None
    part = naming.contextual_part(current)
    if part:
        return part                      # the model or a person wrote the middle part: add the fields
    if current:
        return current, None             # a name that a person chose: keep it as the description
    line = naming.describe_prompt(prompt, naming.DESCRIPTION_MAX)
    return (line, None) if line else None


def name_command(what, env=None, model=None, who=None, cwd=None):
    """`ai-title name`: set the title of the conversation of this shell. Returns (exit code, line)."""
    env = os.environ if env is None else env
    where, conversation_id = server(env), str(env.get('ANTIGRAVITY_CONVERSATION_ID') or '').strip()
    if not where or not conversation_id:
        return 1, ('ai-title name: this shell is not a shell of an Antigravity conversation '
                   '(ANTIGRAVITY_LS_ADDRESS and ANTIGRAVITY_CONVERSATION_ID are necessary)')
    part = naming.contextual_part(what)
    found = naming.style_problems(part[0]) if part else ['the title is not purpose(area): Description #ref']
    if found:
        return 1, 'ai-title name: ' + '; '.join(found)
    try:
        title = title_for(part[0], conversation(conversation_id, where), cwd or os.getcwd(), model, who or part[1])
        set_title(conversation_id, title, where)
    except (OSError, ValueError) as error:
        return 1, f'ai-title name: the conversation service did not accept the title ({error})'
    return 0, title
