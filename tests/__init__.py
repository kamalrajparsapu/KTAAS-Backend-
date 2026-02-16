import sys
import os

os.environ["ENVIRONMENT"] = "test"

from config import configs
myPath = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, myPath + "/../")
