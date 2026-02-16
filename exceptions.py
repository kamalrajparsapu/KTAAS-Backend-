# -*- coding: utf-8 -*-
class GenaicoreException(Exception):
    """Base class for exceptions raised by genaicore  modules"""


class GenaicoreMethodException(Exception):
    """Base class for exceptions raised by genaicore  modules"""

    def __init__(self, message):
        super().__init__(str(message))


class GenaicoreComputeException(Exception):
    """Base class for exceptions raised by genaicore  modules"""

    def __init__(self):
        super().__init__(str("API Name is not available currently"))
