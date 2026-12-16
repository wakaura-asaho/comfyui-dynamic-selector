import logging
from collections import Counter

from comfy_api.latest import io
from .define import define
from .dynamic_selector import DynamicCombo
from .schema_define_helper import SchemaDefineHelper

logger = logging.getLogger(define.logger_name)


class FloatIterator(io.ComfyNode):
    """
    Iterate through a collection of primitive value types: float.
    """

    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="FloatIterator",
            display_name="Float Iterator",
            description="Iterate through a collection of primitive value types: float.",
            category=define.author,
            inputs=[
                SchemaDefineHelper.iterator_float_input("initialization", "Start", 0.0),
                SchemaDefineHelper.iterator_float_input("condition", "Stop", 10.0),
                SchemaDefineHelper.iterator_float_input("update", "Increment", 0.5),
            ],
            outputs=[
                io.Float.Output(
                    id="float",
                    display_name="FLOAT",
                    is_output_list=True,
                ),
            ],
            accept_all_inputs=True,
        )

    @classmethod
    def check_valid_condition(
        cls, initialization: float, condition: float, update: float
    ) -> bool | str:
        if update == 0:
            return "Increment cannot be zero."
        if update > 0 and initialization >= condition:
            return "With a positive increment, Start must be less than Stop."
        if update < 0 and initialization <= condition:
            return "With a negative increment, Start must be greater than Stop."
        return True

    @classmethod
    def validate_inputs(
        cls,
        initialization: float,
        condition: float,
        update: float,
        **kwargs,
    ) -> bool | str:
        return cls.check_valid_condition(initialization, condition, update)

    @classmethod
    def execute(
        cls,
        initialization: float,
        condition: float,
        update: float,
        **kwargs,
    ) -> io.NodeOutput:
        values = []
        current = initialization
        if update > 0:
            while current < condition:
                values.append(current)
                current = round(current + update, 10)
        else:
            while current > condition:
                values.append(current)
                current = round(current + update, 10)
        return io.NodeOutput(values)


class IntIterator(io.ComfyNode):
    """
    Iterate through a range of integers.
    """

    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="IntIterator",
            display_name="Int Iterator",
            description="Iterate through a range of integers.",
            category=define.author,
            inputs=[
                SchemaDefineHelper.iterator_int_input("initialization", "Start", 0),
                SchemaDefineHelper.iterator_int_input("condition", "Stop", 10),
                SchemaDefineHelper.iterator_int_input("update", "Increment", 1),
            ],
            outputs=[
                io.Int.Output(
                    id="int",
                    display_name="INT",
                    is_output_list=True,
                ),
            ],
            accept_all_inputs=True,
        )

    @classmethod
    def check_valid_condition(
        cls, initialization: int, condition: int, update: int
    ) -> bool | str:
        if update == 0:
            return "Increment cannot be zero."
        if update > 0 and initialization >= condition:
            return "With a positive increment, Start must be less than Stop."
        if update < 0 and initialization <= condition:
            return "With a negative increment, Start must be greater than Stop."
        return True

    @classmethod
    def validate_inputs(
        cls,
        initialization: int,
        condition: int,
        update: int,
        **kwargs,
    ) -> bool | str:
        return cls.check_valid_condition(initialization, condition, update)

    @classmethod
    def execute(
        cls,
        initialization: int,
        condition: int,
        update: int,
        **kwargs,
    ) -> io.NodeOutput:
        return io.NodeOutput(list(range(initialization, condition, update)))


class StringIterator(io.ComfyNode):
    """
    Iterate through a list of strings split by a configurable delimiter.
    Optional start and end tokens limit the run to a matching slice.
    """

    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="StringIterator",
            display_name="String Iterator",
            description=(
                "Iterate through a list of strings split by a configurable delimiter. "
                "Optional start and end tokens limit the run to a matching slice."
            ),
            category=define.author,
            inputs=[
                io.String.Input(
                    id="items",
                    display_name="Items",
                    multiline=True,
                    default="",
                    tooltip="String list to split into iterator items.",
                ),
                SchemaDefineHelper.split_mode_input(
                    tooltip="Choose how to split the string into items."
                ),
                SchemaDefineHelper.custom_delimiter_input(),
                io.Boolean.Input(
                    id="allow_empty_items",
                    default=False,
                    tooltip="Include empty strings in the output list after splitting.",
                ),
                io.String.Input(
                    id="start_token",
                    default="",
                    tooltip=(
                        "Case-insensitive substring. The run starts at the first item "
                        "that contains this text. Leave empty to start at the first item. "
                        "If no item matches, the iterator yields nothing."
                    ),
                ),
                io.String.Input(
                    id="end_token",
                    default="",
                    tooltip=(
                        "Case-insensitive substring, checked only on items after the "
                        "start item. The run includes that matching item. Leave empty, "
                        "or if nothing later matches, to run through the last item."
                    ),
                ),
            ],
            outputs=[
                io.String.Output(
                    id="string",
                    display_name="STRING",
                    is_output_list=True,
                ),
            ],
            accept_all_inputs=True,
        )

    @staticmethod
    def _warn_duplicate_items(values: list[str]) -> None:
        for item, count in Counter(values).items():
            if count >= 2:
                logger.warning(
                    "String Iterator: item %r appears %d times.",
                    item,
                    count,
                )

    @staticmethod
    def _contains_token(item: str, token: str) -> bool:
        return token.casefold() in item.casefold()

    @classmethod
    def _slice_by_tokens(
        cls, values: list[str], start_token: str, end_token: str
    ) -> list[str]:
        """Keep items from the first start-token match through the end-token match.

        The end token is applied only to items after the start item. An empty
        start token begins at the first item. An empty end token, or an end
        token that never matches, runs through the last item. When a start
        token is set and nothing matches, the result is empty.
        """
        start_token = (start_token or "").strip()
        end_token = (end_token or "").strip()

        if start_token:
            start_index = next(
                (
                    index
                    for index, item in enumerate(values)
                    if cls._contains_token(item, start_token)
                ),
                None,
            )
            if start_index is None:
                return []
        else:
            start_index = 0

        if not end_token:
            return values[start_index:]

        end_index = next(
            (
                index
                for index, item in enumerate(values[start_index + 1 :], start_index + 1)
                if cls._contains_token(item, end_token)
            ),
            None,
        )
        if end_index is None:
            return values[start_index:]
        return values[start_index : end_index + 1]

    @classmethod
    def validate_inputs(
        cls,
        items: str,
        split_mode: str = "newline",
        custom_delimiter: str = "|",
        allow_empty_items: bool = False,
        start_token: str = "",
        end_token: str = "",
        **kwargs,
    ) -> bool | str:
        if not items or not items.strip():
            return "Items must not be empty."
        all_items = DynamicCombo._parse_list(
            items,
            split_mode,
            custom_delimiter,
            keep_empty=True,
            strip_items=False,
        )
        if not all_items:
            return "Items must produce at least one string after splitting."
        if not allow_empty_items and any(not s for s in all_items):
            return (
                "Items contain empty entries. Enable Allow Empty Items or remove them."
            )
        parsed = (
            all_items
            if allow_empty_items
            else [s for s in all_items if s]
        )
        selected = cls._slice_by_tokens(parsed, start_token, end_token)
        cls._warn_duplicate_items(selected)
        return True

    @classmethod
    def execute(
        cls,
        items: str,
        split_mode: str = "newline",
        custom_delimiter: str = "|",
        allow_empty_items: bool = False,
        start_token: str = "",
        end_token: str = "",
        **kwargs,
    ) -> io.NodeOutput:
        values = DynamicCombo._parse_list(
            items,
            split_mode,
            custom_delimiter,
            keep_empty=allow_empty_items,
            strip_items=False,
        )
        return io.NodeOutput(cls._slice_by_tokens(values, start_token, end_token))
