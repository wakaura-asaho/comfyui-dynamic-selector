# ComfyUI Dynamic Selector

A collection of utility nodes designed to bring dynamic logic and flexible selection to your ComfyUI workflows.

<p align="center">
<img src="https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/logo.png" alt="Logo" style="display: block; margin: 0 auto; text-align: center;">
</p>

## Nodes Included

### 1. Dynamic Type Selector

An advanced "Switch" or "Router" node that can handle **any** data type (Images, Latents, Models, Strings, etc.). It allows you to choose which input to pass to the output at will.

* **Dynamic Inputs:** Right-click the node to "Add Input" or "Remove Input" to create as many slots as you need (`input_0`, `input_1`, etc.). Slots are optional (hollow sockets) until you connect them.
* **Batch Add/Remove:** The context menu also supports batch add/remove operations and enforces a maximum of 99 inputs.
* **Smart Type Matching:** The node keeps its output type in sync with connected inputs, resetting to wildcard when nothing is connected and locking to the first connected input type once a branch is attached.
* **Lazy Evaluation:** Only the selected branch is evaluated, saving processing time.
* **Boolean Toggle:** When `use_bool_item` is on, it switches between `item_true` and `item_false` indices instead of the `select` index (`select` is ignored while the toggle is on).
* **Random selection:** Enable `random_selection` to pick a connected `input_N` at run time. Connect an optional **Weighted Randomizer** to bias which index is chosen (see below). With no randomizer connected, every non-empty candidate index has equal chance. When random mode is on, manual selection widgets (`select`, boolean index widgets) are disabled in the UI.
* **Index output:** `index` (INT) emits the zero-based `input_N` index used for the current run (manual `select` or random pick).

### 2. Dynamic Dictionary

Maps each dynamic branch to a **string key** and outputs the value for the chosen key (plus the resolved key name). Same dynamic `input_0`, `input_1`, … slots as **Dynamic Type Selector** (shown as `0`, `1`, …), with matching key string widgets you can rename; if a key is left blank, it falls back to `key_N`.

* **Selection:** Use the `selection` combo to pick by key. You can also drive the choice with `use_bool_item`, `bool_item`, `item_true`, and `item_false` (the boolean branch picks keys instead of the main `selection`).
* **Outputs:** `OUTPUT` passes the selected input’s value; `KEY` (STRING) emits the resolved key string for that branch.
* **Smart type matching:** The output type follows connected inputs (wildcard when disconnected, aligned with the first connected branch once wired), same idea as the type selector.
* **Random selection:** Enable `random_selection` to pick among **connected** input `N` indices at run time; connect **Weighted Randomizer** to bias by index. With random mode on, manual key widgets (`selection`, boolean key widgets) are disabled in the UI.
* **Type strict:** Enable `type_strict` to raise an error if connected input `N` values use different Comfy types. If input `0` is connected and switched to type strict, the mis-matched items will be disconnected immediately.
* **Dynamic scaling:** Add or remove entries via the context menu (including batch add/remove), up to the same cap as other dynamic-input nodes.

> [!NOTE]
> **Nodes 2.0:** Edit each key beside its input socket, just as in the classic layout. If the frontend layout is incompatible, the native text fields (`key_0`, `key_1`, …) remain in the node body.
> **Mixing types:** When switching between different types of inputs, the output type changes dynamically; if the switched output does not match the expected input from the downstream node, the link will be disconnected.
> **Same key names:** If more than one items share the same key name, only the first matching item in the list will be picked; using a unique key name is recommended.

### 3. Dynamic Group

Packs multiple inputs of the same type into a unified `GROUP` object, allowing you to manage collections of data as a single stream.

* **Group Packing:** Convert individual inputs (Images, Models, etc.) into a structured group.
* **Type Preservation:** Automatically detects and maintains the underlying data type of the grouped items.
* **Dynamic Scaling:** Add or remove input slots dynamically via the context menu.

### 4. Dynamic Group Selector

Provides advanced nested selection by extracting a specific item from a specific group. This allows for deeper logic control compared to the standard Dynamic Type Selector.

* **Double-Layer Selection:** Select which `GROUP` input to access, then target a specific `index` within that group.
* **Nested Logic:** Perfect for switching between different sets of data (e.g., alternating between different character asset packs).
* **Type Safety:** The `Type Strict` toggle ensures all connected groups share the same data type. If set, the node will raise an error and interrupt execution.
* **Random selection:** With `random_selection` enabled, the node picks a **group** (`input_N`) at run time (optionally weighted via **Weighted Randomizer**), then picks an **item index inside that group uniformly** (not weighted). When random mode is on, `select_group` and `index` widgets are disabled in the UI.
* **Index outputs:** `group_index` (INT) is the chosen group’s `input_N` index; `index` (INT) is the item index inside that group.

### 5. Dynamic Combo

A string manipulation node that creates a searchable dropdown (Combo Box) directly from a text list.

* **Real-time Updates:** Type a list of items into the text area, and the dropdown menu updates instantly.
* **Multiple Split Modes:** Parse your list using newlines, commas, semicolons, pipes (`|`), a **custom delimiter**, or **regex**.
* **Outputs:** Returns the selected string, its zero-based index in the list, the cleaned-up full list, and the selected option as `COMBO`.
* **Random selection:** Enable `random_selection` to pick a line/item from the parsed list each run. An optional **Weighted Randomizer** biases by **list index** (`0` = first item after splitting). When random mode is on, the `choice` combo widget is disabled in the UI.

> [!NOTE]
> **Dynamic Combo and Weighted Randomizer — current limitations**
> * Weight slots on **Weighted Randomizer** do **not** auto-sync to how many lines your `choice_list` produces. Only **Dynamic Type Selector** and **Dynamic Group Selector** support the “sync weight count with linked selector” setting.
> * For weighted combo random, add enough weight widgets on the randomizer yourself so indices `0 … N-1` match your parsed options. Extra weight widgets beyond the list length are ignored; missing indices behave as weight `1` when that index is still eligible.
> * Changing `choice_list` or `split_mode` changes option count without updating the randomizer — recheck weights after edits.

### 6. Weighted Randomizer

Supplies integer weights to selector nodes for biased random picks.

* **Dynamic weight widgets:** `input_0`, `input_1`, … (same naming as selector inputs), added/removed from the node context menu or batch dialog.
* **Output:** Connect `weighted_randomizer` (`W_RANDOMIZER`) to **Dynamic Type Selector**, **Dynamic Group Selector**, **Dynamic Combo**, or **Dynamic Dictionary**.
* **Sync with selectors:** In ComfyUI **Settings → Wakaura → Weighted Randomizer**, enable **Sync weight count with linked selector** so the randomizer’s widget count tracks the maximum `input_N` count across linked type/group selectors (manual add/remove menus are hidden while sync is on).

### 7. Float Iterator

Generates a list of float values from `Start` to `Stop` using a specified `Increment`. ComfyUI fans out the returned list, executing connected downstream nodes once per value.

* **Direction Validation:** Prevents infinite loops by ensuring the increment direction aligns with the start and stop bounds.
* **Precision Guard:** Uses decimal rounding to suppress floating-point drift.

### 8. Int Iterator

Generates a list of integers from `Start` to `Stop` using a specified `Increment`. ComfyUI fans out the list to execute downstream nodes once per value.

### 9. String Iterator

Iterates through a list of strings provided one per line. ComfyUI fans out the list to execute downstream nodes once per string value.

* **Multiple Split Modes:** Parse your list using newlines, commas, semicolons, pipes (`|`), a **custom delimiter**, or **regex**.
* **Allow Empty Items:** Toggle this on to allow empty items passed through the execution.
* **Start Token** and **End Token:** Optional case-insensitive substrings that limit the run to a slice of the list. Leave both empty to iterate every item.
  * **Start Token** begins at the first item that contains it. If nothing matches, the iterator yields no items.
  * **End Token** is checked only on items after the start item. The run includes that matching item. If the token is empty, or nothing later matches, the run continues through the last item.

  For this list:

  ```
  Apple
  Banna
  Candy
  Durian
  Eggplant
  ```

  | Start Token | End Token | Items run |
  |---|---|---|
  | `y` | *(empty)* | `Candy`, `Durian`, `Eggplant` |
  | `x` | *(empty)* | *(none — no item contains `x`)* |
  | `b` | `p` | `Banna`, `Candy`, `Durian`, `Eggplant` |

![String Iterator](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/iterator_string_updated.png)

**Iterator loop cooldown (global):** Configure a single cooldown in **Settings → Wakaura → Iterator**:

* **Iterator loop cooldown (seconds)** — Pause between list steps on **heavy** downstream nodes only (`0` = disabled). Fast prep steps (for example `CLIPTextEncode`) are not paced.
* **Extra cooldown nodes** — **Search & add nodes…** opens a searchable picker (same node catalog as the graph) to add custom `class_type` values to the allowlist without typos.

Built-in cooldown node types include core samplers (`KSampler`, `KSamplerAdvanced`, `SamplerCustom`, `SamplerCustomAdvanced`), common VAE encode/decode nodes, `ImageUpscaleWithModel`, `LatentUpscale` / `LatentUpscaleBy`, and `SeedVR2VideoUpscaler`. Extras are stored in `ds_settings.json` as `iterator_execution_break_extra_node_types` (comma-separated `class_type` strings). Values sync from the ComfyUI settings UI via `/api/wakaura/dynamic-selector/settings`.

---

## Extension settings

In ComfyUI **Settings → Wakaura**:

| Section | Setting | Purpose |
|--------|---------|--------|
| **Dynamic Selector** | Dynamic socket growth | Grow or compact `input_N` sockets as you connect or disconnect (when disabled, use the context menu only). |
| **Dynamic Selector** | Auto-collapse empty inputs | When socket growth is on, trim trailing empty slots and keep indices compact. |
| **Iterator** | Iterator loop cooldown (seconds) | Global pause between iterator list steps on allowlisted heavy nodes (`iterator_execution_break_seconds` in `ds_settings.json`). |
| **Iterator** | Extra cooldown nodes | Manage extra allowlisted node types via **Search & add nodes…** (`iterator_execution_break_extra_node_types`). |
| **Weighted Randomizer** | Sync weight count with linked selector | Match weight widget count to linked type/group selector inputs (see limitations for **Dynamic Combo** above). |

Defaults are stored in `ds_settings.json` at the pack root and can be updated from the UI. The built-in execution-break allowlist is also exposed at `GET /api/wakaura/dynamic-selector/execution-break-defaults`.

---

## Example Usage

The image below demonstrates the combination of a custom combo and outputs its zero-based index to the selection widget.

![Switch_Image](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/switch_image.png)

To add or remove an input from the `DynamicTypeSelector`, use the right-click context menu.

![Inputs](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/inputs.png)

The first data connected to any of the inputs will determine the types of the rest of the nodes. When the last node is disconnected from the inputs, the type will be reset to `any`.

You can also add/remove multiple inputs with the `Batch Add/Remove Inputs`.

![Bulk Add/Remove Inputs](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/bulk_input_control.png)

Use `use_bool_item` to select an item conditionally as an output.

When the toggle is on, the `select` index will not be used, and the widget will be greyed out.

![Bool_Item](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/bool_item02.png)

Use Dynamic Group to collect data of the same type and pack them into a group, creating a nested data flow execution.

You can then use the Group Selector to extract the data from the group and pass it through the OUTPUT socket.

![Group_Selection](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/grouped_selection.png)

If `Type Strict` is set to `True`, the node will check if the data type stored in each group is the same; if not the same, an error is raised.

![Group_Selection](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/grouped_selection_type_check.png)

### Dynamic Dictionary

Several images feed **Dynamic Dictionary** with distinct keys (for example character names); choosing `selection` passes that image on `OUTPUT` and echoes the key on `KEY` (here wired to **Preview Image** and **Preview as Text**).

![Dynamic Dictionary](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/dictionary.png)

### Randomized selection

Enable `random_selection` on a selector or **Dynamic Combo**, optionally connect **Weighted Randomizer**, and wire the chosen branch or string into the rest of the graph. Each queue run can pick a different input or list item.

![Randomized selection](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/randomized_selection.png)

Example workflow: [`workflows/example_workflow_randomizer.json`](workflows/example_workflow_randomizer.json)

### Iterators

* **Float Iterator with KSampler:** Connect `Float Iterator` to the KSampler `CFG` input to test the model's behavior across different CFG values in sequence.

    ![Float Iterator with KSampler](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/iterator_float.png)

* **Float Iterator with Model Patcher:** Connect `Float Iterator` to model patchers like `FreeU_V2` to evaluate parameter sweeps.

    ![Float Iterator with FreeU_V2](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/iterator_float2.png)

* **String Iterator with Prompts:** Connect `String Iterator` to prompt fields to compare the effects of different prompts on the generated results.

    ![String Iterator with Prompts](https://github.com/wakaura-asaho/comfyui-dynamic-selector/blob/main/docs/iterator_string.png)

* **Cooldown between heavy steps:** With **Iterator loop cooldown** set above `0`, a multi-item iterator run pauses between each list index only on allowlisted nodes (for example, between successive `KSampler` calls), which can help thermals/VRAM on long batch graphs without slowing lightweight nodes in between.

> [!NOTE]
> The iterator example workflows use ComfyUI’s built-in `Text Format` node.

Example workflows in the `workflows` folder:

| File | Description |
|------|-------------|
| `example_workflow.json` | Dynamic Type Selector basics |
| `example_workflow_gs.json` | Dynamic Group and Group Selector |
| `example_workflow_iterator.json` | Float / string iterators |
| `example_workflow_randomizer.json` | `random_selection` with Weighted Randomizer |
| `QwenImage2.1_FacialExpressions` | Use a String Iterator to create 27 facial expressions in one run |

---

## Installation

Version **1.5.11** requires **ComfyUI 0.36.0 or later** and **comfyui-frontend-package 1.52.7 or later**. If you use an older release, update ComfyUI and its dependencies together before installing this pack. See [why the minimum versions changed](#compatible-versions-and-notices).

### Method 1: ComfyUI Manager (Recommended)

1. Install [ComfyUI-Manager](https://github.com/ltdrdata/ComfyUI-Manager).
2. Click on **"Install via Git URL"**.
3. Paste the URL of this repository.
4. Restart ComfyUI.

### Method 2: Manual Installation

1. Open a terminal in your `ComfyUI/custom_nodes` folder.
2. Clone this repository:

```bash
git clone https://github.com/wakaura-asaho/comfyui-dynamic-selector.git
```

3. Restart ComfyUI.

---

## File Structure

To keep the logic and UI clean, this extension uses:

* `dynamic_selector.py`: Backend logic and node definitions for selectors, groups, combo, dictionary, and weighted randomizer.
* `schema_define_helper.py`: Shared schema helpers (dynamic inputs, keys, weights) for node definitions.
* `dynamic_iterator.py`: Backend logic and node definitions for iterators.
* `iterator_execution.py`: Runtime hook that applies iterator loop cooldown during list execution on allowlisted node types.
* `execution_break_config.py`: Built-in cooldown allowlist and reading of `ds_settings.json` cooldown keys.
* `web/ds_common.js`: Shared browser helpers (dynamic sockets, batch dialog, widget state, weighted-randomizer sync).
* `web/dynamic_type_selector.js`, `dynamic_group.js`, `dynamic_group_selector.js`, `dynamic_dictionary.js`, `dynamic_combo.js`, `weighted_randomizer.js`: Per-node UI.
* `ds_settings.js` / `ds_settings.json`: ComfyUI settings panel and persisted defaults (socket growth, iterator cooldown, randomizer sync).
* `ds_execution_break_nodes.js`: Searchable **Extra cooldown nodes** picker UI for the Iterator settings section.

## Usage Tips

> [!TIP]
> **Dynamic Type Selector:** When using the "Add Input" feature, connect your main data type to any inputs. This "locks" the node to that data type, ensuring all subsequent inputs and the output match correctly.

> [!TIP]
> **Dynamic Group Selector:** Use the `Type Strict` toggle when your workflow demands consistent data types across all groups, or disable it for more flexible, heterogeneous data handling.

> [!TIP]
> **Random selection:** Turn on `random_selection` when you want variety per run without changing the workflow. Use **Weighted Randomizer** when some branches or combo lines should be picked more often than others.

> [!TIP]
> **Iterator cooldown:** Use a modest cooldown (for example, 2–10 seconds) when batching many KSampler or upscale steps from an iterator. Add custom heavy nodes through **Search & add nodes…** if your graph uses non-core node types that should pause between iterations.

## Compatible Versions and Notices

This pack uses the ComfyUI V3 extension API (`ComfyExtension`). Version **1.5.11** raises the minimum versions for two reasons.

* **ComfyUI 0.36.0** introduced the `asset_manager` argument that the iterator cooldown hook expects in `execution.execute`. Earlier releases omit this argument, so workflow execution can fail even when the cooldown is disabled.
* **Frontend 1.52.7** is the version ComfyUI 0.36.0 specifies in its [requirements file](https://github.com/Comfy-Org/ComfyUI/blob/v0.36.0/requirements.txt). The pack uses the same minimum to keep the frontend and backend requirements in sync.

Dynamic Dictionary's layout is tested in both Nodes 2.0 and classic mode with ComfyUI 0.49.0 and frontend 1.61.21.

### Earlier releases

* Pack version: 1.3.00 (weighted randomizer, `random_selection`, extension settings API).
* Pack version: 1.4.00 (Iterator loop cooldown, selector `index` / `group_index` outputs).
