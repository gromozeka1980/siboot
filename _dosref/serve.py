# Dev static server that can also save POSTed screenshots.  usage: serve.py PORT [ROOT] [SHOTDIR]
# Text editor endpoints (web/remake/editor.html):
#   POST /__save   {file, path, value}  sets one value inside a translation JSON under assets/i18n/ru/
#   GET  /__edits                       the queue of AI requests (remake_art/edits.json)
#   POST /__edits  {item}               adds or updates a request (by id)
import http.server, json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1])
root = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else here
shots = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(here, 'shots')
art = os.path.join(here, '..', 'remake_art')
edits_file = os.path.join(art, 'edits.json')
os.makedirs(shots, exist_ok=True)
os.chdir(root)
editable = os.path.realpath(os.path.join(root, 'assets', 'i18n', 'ru'))

def load_edits():
    try: return json.load(open(edits_file, encoding='utf8'))
    except (OSError, ValueError): return []

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def reply(self, code, body, kind='application/json'):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode('utf8')
        self.send_response(code); self.send_header('Content-Type', kind + '; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == '/__edits': return self.reply(200, load_edits())
        super().do_GET()
    def do_POST(self):
        data = self.rfile.read(int(self.headers['Content-Length']))
        if self.path == '/__review':  # art review decisions (web/remake/review.html) -> remake_art/review.json
            open(os.path.join(art, 'review.json'), 'wb').write(data)
        elif self.path == '/__save':
            req = json.loads(data)
            f = os.path.realpath(os.path.join(root, req['file']))
            if not f.startswith(editable + os.sep) or not f.endswith('.json'):  # only the Russian translation files
                return self.reply(403, {'error': 'not editable: ' + req['file']})
            raw = open(f, encoding='utf8').read()
            indent = 1 if raw.startswith('{\n ') or raw.startswith('{\r\n ') else 2
            doc = json.loads(raw); node = doc
            for k in req['path'][:-1]: node = node[k]
            node[req['path'][-1]] = req['value']
            open(f, 'w', encoding='utf8', newline='\n').write(json.dumps(doc, ensure_ascii=False, indent=indent) + '\n')
            return self.reply(200, {'ok': True})
        elif self.path == '/__edits':
            item = json.loads(data); items = load_edits()
            item.setdefault('id', 'e%d' % int(time.time() * 1000)); item.setdefault('at', time.strftime('%Y-%m-%d %H:%M'))
            items = [x for x in items if x['id'] != item['id']] + [item]
            json.dump(items, open(edits_file, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
            return self.reply(200, item)
        else:
            open(os.path.join(shots, os.path.basename(self.path)), 'wb').write(data)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
class S(http.server.ThreadingHTTPServer):
    request_queue_size = 256  # default listen backlog is 5: the game's parallel asset fetches overflowed it -> "Failed to fetch"
    daemon_threads = True
S(('', port), H).serve_forever()
