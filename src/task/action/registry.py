from task.action.base import Action


class ActionRegistry:
    def __init__(self):
        self.actions_dict:dict[str, Action] = {}

    def add(self, action:Action):
        self.actions_dict[action.name] = action

    def get(self, name:str)->Action | None:
        return self.actions_dict.get(name)