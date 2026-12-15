from collections.abc import Callable
from starlette.routing import Route, Match
from starlette.types import Scope

#from src.utils import pp_obj_to_str

class RawRoute(Route):
    def __init__(
        self,
        raw_scope_fn: Callable[[Route, Scope], bool],
        *args, **kwargs
    ):
        self.raw_scope_fn = raw_scope_fn
        super().__init__('/__raw_route__', *args, **kwargs)

    def matches(self, scope: Scope) -> tuple[Match, Scope]:
        #print('RawRoute scope=', pp_obj_to_str(scope))
        if (
            scope["type"] == "http" and
            self.raw_scope_fn(self, scope)
        ):
            child_scope = {"endpoint": self.endpoint, "path_params": {}}
            return Match.FULL, child_scope
        return Match.NONE, {}

