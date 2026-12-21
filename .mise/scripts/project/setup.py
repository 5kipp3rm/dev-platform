#!/usr/bin/env python3
"""Interactive scaffold generator; generated projects own their lifecycle."""

import argparse
import json
import pathlib
import platform
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from project.configuration import validate_project


def choose(label, options, default=0):
    print("\n" + label)
    for i, x in enumerate(options, 1):
        print(f"  {i}. {x}")
    try:
        while True:
            s = input(f"Selection [{default + 1}]: ").strip()
            if not s:
                return options[default]
            if s.isdigit() and 1 <= int(s) <= len(options):
                return options[int(s) - 1]
    except (EOFError, KeyboardInterrupt):
        selected = options[default]
        print(f"Non-interactive session detected; using default: {selected}")
        return selected


def write(root, name, content):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def get_paths(c):
    ds = c.get("directory_structure", "standard")
    if ds == "monorepo":
        return {
            "backend": "packages/backend",
            "frontend": "packages/frontend",
            "mobile": "packages/mobile",
        }
    elif ds == "domain-driven":
        return {
            "backend": "domains/core/backend",
            "frontend": "domains/core/frontend",
            "mobile": "domains/core/mobile",
        }
    else:
        return {"backend": "backend", "frontend": "frontend", "mobile": "mobile"}


def generate(root, c):
    validate_project(c)
    root.mkdir(parents=True, exist_ok=False)
    write(root, "project.json", json.dumps(c, indent=2))
    write(
        root,
        ".gitignore",
        ".local/\nnode_modules/\n.venv/\n.expo/\n__pycache__/\nreports/\n.coverage\n.env\n.env.*\n",
    )
    from scaffold import install

    install(root)
    from project.tool_catalog import render

    write(root, "mise.toml", render(c))
    services = {}
    manifests = []
    tilt = []
    paths = get_paths(c)

    def service(name, image, port, host, build=None, env=None, volume=None):
        s = (
            {"image": image, "ports": [f"127.0.0.1:{host}:{port}"]}
            if host
            else {"image": image}
        )
        if build:
            s["build"] = build
        if env:
            s["environment"] = env
        if name == "postgres":
            s["healthcheck"] = {
                "test": ["CMD-SHELL", "pg_isready -U dev -d dev"],
                "interval": "2s",
                "timeout": "3s",
                "retries": 30,
            }
        if name == "redis":
            s["healthcheck"] = {
                "test": ["CMD", "redis-cli", "ping"],
                "interval": "2s",
                "timeout": "3s",
                "retries": 30,
            }
        if volume:
            s["volumes"] = [volume]
        services[name] = s
        container = {
            "name": name,
            "image": image,
            "ports": [{"containerPort": port}],
        }
        if env:
            container["env"] = [{"name": k, "value": v} for k, v in env.items()]
        if build:
            container["imagePullPolicy"] = "IfNotPresent"
            tilt.append(f"docker_build({image!r}, {build!r})")
        pod = {"containers": [container]}
        if name == "postgres":
            container["readinessProbe"] = {
                "exec": {"command": ["pg_isready", "-U", "dev", "-d", "dev"]},
                "periodSeconds": 2,
            }
        elif name == "redis":
            container["readinessProbe"] = {
                "exec": {"command": ["redis-cli", "ping"]},
                "periodSeconds": 2,
            }
        else:
            container["readinessProbe"] = {
                "httpGet": {
                    "path": "/health" if name == "backend" else "/",
                    "port": port,
                },
                "periodSeconds": 3,
            }
        if volume:
            claim = name + "-data"
            manifests.append(
                {
                    "apiVersion": "v1",
                    "kind": "PersistentVolumeClaim",
                    "metadata": {"name": claim},
                    "spec": {
                        "accessModes": ["ReadWriteOnce"],
                        "resources": {"requests": {"storage": "1Gi"}},
                    },
                }
            )
            pod["volumes"] = [
                {"name": "data", "persistentVolumeClaim": {"claimName": claim}}
            ]
            container["volumeMounts"] = [
                {"name": "data", "mountPath": volume.split(":", 1)[1]}
            ]
        manifests.extend(
            [
                {
                    "apiVersion": "apps/v1",
                    "kind": "Deployment",
                    "metadata": {"name": name},
                    "spec": {
                        "replicas": 1,
                        "selector": {"matchLabels": {"app": name}},
                        "template": {
                            "metadata": {"labels": {"app": name}},
                            "spec": pod,
                        },
                    },
                },
                {
                    "apiVersion": "v1",
                    "kind": "Service",
                    "metadata": {"name": name},
                    "spec": {
                        "selector": {"app": name},
                        "ports": [{"port": port, "targetPort": port}],
                    },
                },
            ]
        )
        if name == "postgres":
            workload = manifests[-2]
            workload["kind"] = "StatefulSet"
            workload["spec"]["serviceName"] = "postgres"
            manifests[-1]["spec"]["clusterIP"] = "None"

    if c["database"] == "postgres":
        service(
            "postgres",
            "postgres:16",
            5432,
            None,
            env={
                "POSTGRES_USER": "dev",
                "POSTGRES_PASSWORD": "local-only",
                "POSTGRES_DB": "dev",
            },
            volume="pgdata:/var/lib/postgresql/data",
        )
    if c["redis"]:
        service("redis", "redis:7", 6379, None)
    if c["mail"]:
        service("mail", "axllent/mailpit:v1.21", 8025, c["port"] + 2)
    if c["backend"] != "none":
        bp = paths["backend"]
        if c["backend"] == "python":
            write(
                root,
                f"{bp}/server.py",
                'from http.server import BaseHTTPRequestHandler, HTTPServer\nclass Handler(BaseHTTPRequestHandler):\n def do_GET(self):\n  self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b\'{"status":"ok"}\')\nHTTPServer(("0.0.0.0",8080),Handler).serve_forever()\n',
            )
            docker = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nCMD ["python","server.py"]\n'
        elif c["backend"] == "node":
            write(
                root,
                f"{bp}/server.js",
                "require('http').createServer((req,res)=>{res.setHeader('Content-Type','application/json');res.end(JSON.stringify({status:'ok'}))}).listen(8080,'0.0.0.0');\n",
            )
            docker = 'FROM node:22-alpine\nWORKDIR /app\nCOPY . .\nCMD ["node","server.js"]\n'
        else:
            write(
                root,
                f"{bp}/main.go",
                'package main\nimport ("net/http"; "fmt")\nfunc main(){http.HandleFunc("/",func(w http.ResponseWriter,r *http.Request){w.Header().Set("Content-Type","application/json");fmt.Fprint(w,`{"status":"ok"}`)});http.ListenAndServe(":8080",nil)}\n',
            )
            docker = 'FROM golang:1.24-alpine AS build\nWORKDIR /src\nCOPY . .\nRUN go build -o /server main.go\nFROM alpine:3.21\nCOPY --from=build /server /server\nCMD ["/server"]\n'
        write(root, f"{bp}/Dockerfile", docker)
        service(
            "backend",
            c["name"] + "-backend:dev",
            8080,
            c["port"],
            f"./{bp}",
            (
                {"DATABASE_URL": "postgresql://dev:local-only@postgres:5432/dev"}
                if c["database"] == "postgres"
                else None
            ),
        )
    if c["frontend"] != "none":
        fp = paths["frontend"]
        write(
            root,
            f"{fp}/package.json",
            json.dumps(
                {
                    "private": True,
                    "scripts": {"dev": "vite --host 0.0.0.0"},
                    "dependencies": {
                        "vite": "6.1.0",
                        **(
                            {"react": "19.0.0", "react-dom": "19.0.0"}
                            if c["frontend"] == "react"
                            else ({"vue": "3.5.13"} if c["frontend"] == "vue" else {})
                        ),
                    },
                }
            ),
        )
        write(
            root,
            f"{fp}/index.html",
            '<html><body><div id="app"></div><script type="module" src="/src.js"></script></body></html>',
        )
        src = {
            "react": "import React from 'react'; import {createRoot} from 'react-dom/client'; createRoot(document.getElementById('app')).render(React.createElement('h1',null,'Local development'));",
            "vue": "import {createApp} from 'vue'; createApp({template:'<h1>Local development</h1>'}).mount('#app');",
            "vanilla": "document.getElementById('app').textContent='Local development';",
        }[c["frontend"]]
        write(root, f"{fp}/src.js", src)
        write(
            root,
            f"{fp}/Dockerfile",
            'FROM node:22-alpine\nWORKDIR /app\nCOPY package.json .\nRUN npm install\nCOPY . .\nCMD ["npm","run","dev"]\n',
        )
        service(
            "frontend",
            c["name"] + "-frontend:dev",
            5173,
            c["port"] + 1,
            f"./{fp}",
        )
    if c["mobile"] != "none":
        mp = paths["mobile"]
        write(
            root,
            f"{mp}/package.json",
            json.dumps(
                {
                    "private": True,
                    "main": "expo/AppEntry",
                    "scripts": {"start": "expo start"},
                    "dependencies": {
                        "expo": "~53.0.0",
                        "react": "19.0.0",
                        "react-native": "0.79.5",
                    },
                }
            ),
        )
        write(
            root,
            f"{mp}/App.js",
            "import React from 'react'; import {Text,View} from 'react-native'; export default function App(){return <View style={{padding:60}}><Text>Local mobile development</Text></View>}\n",
        )
        write(
            root,
            f"{mp}/app.json",
            json.dumps(
                {
                    "expo": {
                        "name": c["name"],
                        "slug": c["name"],
                        "platforms": (
                            ["android", "ios"]
                            if c["mobile"] == "both"
                            else [c["mobile"]]
                        ),
                    }
                }
            ),
        )
    from native_tests import install as install_native_tests

    install_native_tests(root, c)
    from test_selection import configure

    configure(root, c)
    if services:
        compose = {"name": c["name"], "services": services}
        if c["database"] == "postgres":
            compose["volumes"] = {"pgdata": {}}
        for name, s in services.items():
            if "build" in s:
                s["develop"] = {"watch": [{"action": "rebuild", "path": s["build"]}]}
        exposed = [n for n in ("backend", "frontend", "mail") if n in services]
        for obj in manifests:
            if obj["kind"] == "Service" and obj["metadata"]["name"] in exposed:
                obj["spec"]["type"] = "NodePort"
                obj["spec"]["ports"][0]["nodePort"] = 30080 + exposed.index(
                    obj["metadata"]["name"]
                )
        from scaffold import infrastructure

        infrastructure(root, c, compose, manifests, tilt)


def main():
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "system"))
    from selection import select

    p = argparse.ArgumentParser()
    p.add_argument("--config")
    p.add_argument("--output")
    p.add_argument("--create", action="store_true")
    a = p.parse_args()
    if a.config:
        c = json.loads(pathlib.Path(a.config).read_text())
    else:
        target = select(choose)
        name = input("Project name: ").strip()
        kind = choose(
            "Project type",
            [
                "backend",
                "frontend",
                "full-stack",
                "mobile",
                "full-stack + mobile",
            ],
        )
        c = {
            "name": name,
            "backend": (
                choose("Backend", ["python", "node", "go"])
                if kind in ("backend", "full-stack", "full-stack + mobile")
                else "none"
            ),
            "frontend": (
                choose("Frontend", ["react", "vue", "vanilla"])
                if kind in ("frontend", "full-stack", "full-stack + mobile")
                else "none"
            ),
            "mobile": (
                choose("Mobile targets", ["android", "ios", "both"])
                if "mobile" in kind
                else "none"
            ),
        }
        c["database"] = (
            choose("Database", ["none", "postgres"])
            if c["backend"] != "none"
            else "none"
        )
        c["redis"] = c["backend"] != "none" and choose("Redis", ["no", "yes"]) == "yes"
        c["mail"] = c["backend"] != "none" and choose("Mailpit", ["no", "yes"]) == "yes"
        c["runtime"] = (
            choose("Runtime", ["compose", "k3d"])
            if c["backend"] != "none" or c["frontend"] != "none"
            else "none"
        )
        c["port"] = int(input("Base host port [18080]: ") or "18080")
        c.update(target)
        if c["runtime"] == "none":
            c["container_runtime"] = "none"
    try:
        validate_project(c, actual=a.create)
    except ValueError as e:
        p.error(str(e))
    root = pathlib.Path(a.output or c["name"]).resolve()
    generate(root, c)
    print("Generated:", root)
    if c["mobile"] in ("ios", "both") and platform.system() != "Darwin":
        print("iOS source generated; native simulator requires macOS.")
    if a.create:
        subprocess.run(["mise", "run", "create"], cwd=root, check=True)


if __name__ == "__main__":
    main()
