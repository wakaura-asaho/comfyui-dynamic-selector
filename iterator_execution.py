import asyncio
import contextvars
import logging
import time
from functools import wraps
from typing import Any, Callable

import comfy.model_management as model_management

from .define import define
from .execution_break_config import read_execution_break_settings

logger = logging.getLogger(define.logger_name)

_dynprompt_var: contextvars.ContextVar[Any | None] = contextvars.ContextVar(
    "dynamic_selector_dynprompt", default=None
)
_patched = False


def _node_class_type(dynprompt: Any, unique_id: str) -> str:
    if dynprompt is None or not dynprompt.has_node(unique_id):
        return ""
    return str(dynprompt.get_node(unique_id).get("class_type", ""))


async def _sleep_execution_break(seconds: float) -> None:
    if seconds <= 0:
        return
    deadline = time.monotonic() + seconds
    while True:
        model_management.throw_exception_if_processing_interrupted()
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        await asyncio.sleep(min(0.05, remaining))


def install_execution_break_hook() -> None:
    global _patched
    if _patched:
        return
    import execution

    orig_execute = execution.execute
    orig_map = execution._async_map_node_over_list
    orig_context = getattr(execution, "CurrentNodeContext", None)
    paced_item = contextvars.ContextVar("dynamic_selector_paced_item", default=None)

    @wraps(orig_execute)
    async def execute_with_dynprompt(server: Any, dynprompt: Any, *args: Any, **kwargs: Any) -> Any:
        token = _dynprompt_var.set(dynprompt)
        try:
            return await orig_execute(server, dynprompt, *args, **kwargs)
        finally:
            _dynprompt_var.reset(token)

    def node_context(prompt_id: str, node_id: str, list_index: int | None = None) -> Any:
        item = paced_item.get()
        if item and list_index == 0 and item[:2] == (prompt_id, node_id):
            list_index = item[2]
        return orig_context(prompt_id, node_id, list_index)

    @wraps(orig_map)
    async def map_with_execution_break(
        prompt_id: str,
        unique_id: str,
        obj: Any,
        input_data_all: dict,
        func: str,
        allow_interrupt: bool = False,
        execution_block_cb: Callable | None = None,
        pre_execute_cb: Callable | None = None,
        v3_data: dict | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        async def run(inputs: dict, callback: Callable | None) -> list[Any]:
            return await orig_map(
                prompt_id, unique_id, obj, inputs, func,
                allow_interrupt=allow_interrupt, execution_block_cb=execution_block_cb,
                pre_execute_cb=callback, v3_data=v3_data, **kwargs,
            )

        dynprompt = _dynprompt_var.get()
        if dynprompt is None or getattr(obj, "INPUT_IS_LIST", False):
            return await run(input_data_all, pre_execute_cb)
        count = max(map(len, input_data_all.values()), default=0)
        if count <= 1:
            return await run(input_data_all, pre_execute_cb)
        pause, allowlist = read_execution_break_settings()
        if pause <= 0 or _node_class_type(dynprompt, unique_id) not in allowlist:
            return await run(input_data_all, pre_execute_cb)

        results = []
        for i in range(count):
            if i:
                await _sleep_execution_break(pause)
            single = {k: [v[i if i < len(v) else -1]] for k, v in input_data_all.items()}
            token = paced_item.set((prompt_id, unique_id, i))
            try:
                callback = (lambda _, index=i: pre_execute_cb(index)) if pre_execute_cb is not None else None
                results.extend(await run(single, callback))
            finally:
                paced_item.reset(token)
        return results

    execution.execute = execute_with_dynprompt
    if orig_context is not None:
        execution.CurrentNodeContext = node_context
    execution._async_map_node_over_list = map_with_execution_break
    _patched = True
    logger.debug("Installed iterator execution-break hook.")
