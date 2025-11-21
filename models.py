from typing import List

class Component:
    def __init__(self, id: str, type: str, boundary: str = None):
        self.id = id
        self.type = type
        self.boundary = boundary

class DataStore:
    def __init__(self, id: str, type: str, boundary: str = None):
        self.id = id
        self.type = type
        self.boundary = boundary

class DataFlow:
    def __init__(self, source: str, target: str):
        self.source = source
        self.target = target

class SystemModel:
    def __init__(self):
        self.components: List[Component] = []
        self.datastores: List[DataStore] = []
        self.dataflows: List[DataFlow] = []

    def add_component(self, component: Component):
        self.components.append(component)

    def add_datastore(self, datastore: DataStore):
        self.datastores.append(datastore)

    def add_dataflow(self, dataflow: DataFlow):
        self.dataflows.append(dataflow)
