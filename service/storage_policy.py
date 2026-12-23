"""Owner-machine storage rule switch (SIB-MCP-MODELING-001 v2.7 L1-L4)."""
import os

ENV = 'SIBAMBO_ALLOW_ANY_DRIVE'

def allow_any_drive() -> bool:
    return os.environ.get(ENV) == '1'
