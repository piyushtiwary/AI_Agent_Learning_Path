from __future__ import annotations

from agents.base_agent import BaseAgent
from models.course_schema import CourseGraph, CourseGraphEdge, CourseGraphNode


class KnowledgeGraphAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(name="knowledge_graph")

    async def run(self, topic: str, modules: list[str]) -> CourseGraph:
        root = CourseGraphNode(id="topic", label=topic)
        nodes = [root]
        edges = []

        for index, module in enumerate(modules, start=1):
            node_id = f"m{index}"
            nodes.append(CourseGraphNode(id=node_id, label=module))
            edges.append(CourseGraphEdge(source="topic", target=node_id))

        return CourseGraph(nodes=nodes, edges=edges)
