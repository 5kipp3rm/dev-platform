import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from testing.backend.checks import *
from testing.frontend.checks import *
from testing.database.checks import *
from testing.redis.checks import *
from testing.mailpit.checks import *
from testing.mobile.checks import *
from testing.docker.checks import *
from testing.compose.checks import *
from testing.networking.checks import *
from testing.security.checks import *
from testing.platform.checks import *
