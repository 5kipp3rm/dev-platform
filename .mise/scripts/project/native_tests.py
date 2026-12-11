import json


def install(root, c):
    def w(name, text):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    if c["database"] == "postgres":
        w(
            "backend/migrations/001_initial.sql",
            "CREATE TABLE local_probe(id integer PRIMARY KEY);\n",
        )
    if c["backend"] == "go":
        p = root / "backend/main.go"
        x = (
            p.read_text()
            .replace('func main(){http.HandleFunc("/",func', "func handler")
            .replace(
                ")});http.ListenAndServe",
                ')};func main(){http.HandleFunc("/",handler);http.ListenAndServe',
            )
        )
        p.write_text(x)
        w("backend/go.mod", "module localdev/backend\n\ngo 1.22\n")
        w(
            "backend/main_test.go",
            'package main\nimport("testing";"net/http/httptest")\nfunc TestHealth(t *testing.T){w:=httptest.NewRecorder();handler(w,httptest.NewRequest("GET","/health",nil));if w.Body.String()!=`{"status":"ok"}`{t.Fatal(w.Body.String())}}\n',
        )
    if c["backend"] == "python":
        w(
            "backend/requirements.txt",
            "# Standard library only; add runtime dependencies here.\n",
        )
        p = root / "backend/server.py"
        p.write_text(
            p.read_text().replace(
                'HTTPServer(("0.0.0.0",8080),Handler).serve_forever()',
                'if __name__ == "__main__": HTTPServer(("0.0.0.0",8080),Handler).serve_forever()',
            )
        )
        w(
            "backend/test_server.py",
            "from server import Handler\nfrom unittest.mock import Mock\ndef test_health():\n h=Mock(); Handler.do_GET(h); h.send_response.assert_called_once_with(200); h.wfile.write.assert_called_once_with(bytes([123,34,115,116,97,116,117,115,34,58,34,111,107,34,125]))\n",
        )
    if c["backend"] == "node":
        w(
            "backend/server.js",
            "const http=require('http'); function handler(req,res){res.setHeader('Content-Type','application/json');res.end(JSON.stringify({status:'ok'}))} if(require.main===module)http.createServer(handler).listen(8080,'0.0.0.0');module.exports=handler;\n",
        )
        w(
            "backend/server.test.js",
            "const test=require('node:test'),assert=require('node:assert/strict'),handler=require('./server');test('health',()=>handler({}, {setHeader(){},end(x){assert.equal(x,'{\"status\":\"ok\"}')}}));\n",
        )
        w(
            "backend/package.json",
            json.dumps(
                {
                    "scripts": {
                        "test": "node --test",
                        "coverage": "node --experimental-test-coverage --test --test-coverage-lines=80",
                    }
                }
            ),
        )
    for service in ("frontend", "mobile"):
        if c[service] == "none":
            continue
        p = root / service / "package.json"
        data = json.loads(p.read_text())
        data["scripts"].update(
            {
                "test": "node --test",
                "coverage": "node --experimental-test-coverage --test --test-coverage-lines=80",
            }
        )
        p.write_text(json.dumps(data, indent=2))
        label = (
            "Local development" if service == "frontend" else "Local mobile development"
        )
        w(service + "/message.cjs", f"module.exports = () => {label!r};\n")
        w(
            service + "/message.test.cjs",
            f"const test=require('node:test'),assert=require('node:assert/strict');test('message',()=>assert.equal(require('./message.cjs')(),{label!r}));\n",
        )
        p = root / service / ("src.js" if service == "frontend" else "App.js")
        x = p.read_text()
        x = 'import message from "./message.cjs";\n' + x.replace(
            repr(label), "message()"
        ).replace(">Local mobile development<", ">{message()}<").replace(
            "template:'<h1>Local development</h1>'",
            "template:'<h1>'+message()+'</h1>'",
        )
        p.write_text(x)
    if c["frontend"] != "none":
        p = root / "frontend/package.json"
        d = json.loads(p.read_text())
        d["scripts"]["e2e"] = "playwright test"
        d["devDependencies"] = {"@playwright/test": "1.51.1"}
        p.write_text(json.dumps(d, indent=2))
        w(
            "frontend/browser.spec.js",
            f"const {{test,expect}}=require('@playwright/test');test('page',async({{page}})=>{{await page.goto('http://127.0.0.1:{c['port'] + 1}');await expect(page.locator('#app')).toContainText('Local development')}});\n",
        )
        # node test discovers only explicit unit file
        d["scripts"]["test"] = "node --test message.test.cjs"
        d["scripts"]["coverage"] = (
            "node --experimental-test-coverage --test --test-coverage-lines=80 message.test.cjs"
        )
        p.write_text(json.dumps(d, indent=2))
