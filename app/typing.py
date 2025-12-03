# app/typing.py
from __future__ import annotations

from typing import Any, Dict, Mapping, MutableMapping, Optional, TypedDict

JSONDict = Dict[str, Any]
ReadonlyJSON = Mapping[str, Any]
MutableJSON = MutableMapping[str, Any]

class LeadRefTD(TypedDict, total=False):
    external_key: str
    email: str
    phone: str

Payload = Optional[JSONDict]
