class Node:
    """Nyja e listës së lidhur: mban një vlerë dhe referencën te nyja tjetër."""

    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node
