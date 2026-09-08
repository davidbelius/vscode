# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Only VM transport settings survive between distinct GUI cases."""


def case_settings(previous, staged):
    settings = {key: value for key, value in previous.items()
                if key.startswith("remote.SSH.") or key == "extensions.supportNodeGlobalNavigator"}
    settings.update({"workbench.colorTheme": "Default Dark Modern",
                     "workbench.editor.titleScrollbarSizing": "large"})
    settings.update(staged)
    return settings

