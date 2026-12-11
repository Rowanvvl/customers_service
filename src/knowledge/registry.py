from knowledge.provider import KnowledgeProvider


class KnowledgeRegistry:
    def __init__(self,provider_objects:list[KnowledgeProvider]):
        self.provider_dicts = {
            provider_obj.provider_id : provider_obj
            for provider_obj in provider_objects
        }

    def get_provider_by_id(self,provider_id :str)->KnowledgeProvider:
        return self.provider_dicts.get(provider_id)