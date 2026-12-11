from service_common import *


def database_connection():
    assert sql("SELECT 1") == "1"


def database_migrations():
    files = sorted((ROOT / "backend/migrations").glob("*.sql"))
    assert files, "No application migrations supplied"
    name = "probe_" + uuid.uuid4().hex
    exec_service("postgres", "createdb", "-U", "dev", name)
    try:
        for file in files:
            exec_service(
                "postgres",
                "psql",
                "-U",
                "dev",
                "-d",
                name,
                "-v",
                "ON_ERROR_STOP=1",
                "-c",
                file.read_text(),
            )
        assert (
            exec_service(
                "postgres",
                "psql",
                "-U",
                "dev",
                "-d",
                name,
                "-At",
                "-c",
                "SELECT to_regclass('public.local_probe')",
            )
            == "local_probe"
        )
    finally:
        exec_service("postgres", "dropdb", "-U", "dev", "--if-exists", name)


def database_crud():
    assert (
        sql(
            "BEGIN; CREATE TEMP TABLE probe(id int); INSERT INTO probe VALUES(1); UPDATE probe SET id=2; SELECT id FROM probe; DELETE FROM probe; ROLLBACK;"
        )
        .splitlines()
        .count("2")
        == 1
    )


def database_backup():
    name = "probe_" + uuid.uuid4().hex
    other = name + "_restore"
    try:
        exec_service("postgres", "createdb", "-U", "dev", name)
        exec_service("postgres", "createdb", "-U", "dev", other)
        exec_service(
            "postgres",
            "psql",
            "-U",
            "dev",
            "-d",
            name,
            "-c",
            "CREATE TABLE probe(id int); INSERT INTO probe VALUES(42)",
        )
        dump = exec_service("postgres", "pg_dump", "-U", "dev", name)
        p, _ = live()
        prefix = (
            [
                "kubectl",
                "--kubeconfig",
                str(ROOT / ".local/kubeconfig"),
                "exec",
                "-i",
                "statefulset/postgres",
                "--",
            ]
            if p["runtime"] == "k3d"
            else [
                "docker",
                "compose",
                "-p",
                p["name"],
                "-f",
                str(ROOT / "infrastructure/compose/compose.json"),
                "exec",
                "-T",
                "postgres",
            ]
        )
        subprocess.run(
            prefix + ["psql", "-U", "dev", "-d", other, "-v", "ON_ERROR_STOP=1"],
            input=dump,
            text=True,
            check=True,
            timeout=180,
        )
        assert (
            exec_service(
                "postgres",
                "psql",
                "-U",
                "dev",
                "-d",
                other,
                "-At",
                "-c",
                "SELECT id FROM probe",
            )
            == "42"
        )
    finally:
        for db in (name, other):
            exec_service("postgres", "dropdb", "-U", "dev", "--if-exists", db)
