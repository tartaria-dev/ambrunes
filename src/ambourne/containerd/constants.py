# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import pwd
from typing import Final

from shared.utils import get_usr_ctrname, get_usr_hash

### user info

USR_HASH: Final[str] = get_usr_hash(pwd.getpwuid(os.getuid()).pw_name)
USR_CTRNAME: Final[str] = get_usr_ctrname(USR_HASH)
