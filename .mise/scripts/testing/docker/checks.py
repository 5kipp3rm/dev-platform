from service_common import *


def docker_check():
    sys.path.insert(0, str(ROOT / ".mise/scripts"))
    from common import docker

    docker()
