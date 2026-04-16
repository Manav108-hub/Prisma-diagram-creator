import re
from graphviz import Digraph


class PrismaVisualizer:
    def __init__(self, schema_path):
        self.schema_path = schema_path
        self.models = {}

    def parse_schema(self):
        with open(self.schema_path, 'r') as file:
            content = file.read()

        model_blocks = re.findall(r'model\s+(\w+)\s+\{([^}]*)\}', content, re.DOTALL)

        for model_name, body in model_blocks:
            fields = []
            relations = []

            lines = body.strip().split("\n")

            for line in lines:
                line = line.strip()
                if not line or line.startswith("//"):
                    continue

                parts = line.split()
                if len(parts) < 2:
                    continue

                field_name = parts[0]
                field_type = parts[1]

                # Detect relation
                if "@relation" in line or field_type[0].isupper():
                    relations.append((field_name, field_type.replace("?", "").replace("[]", "")))

                fields.append((field_name, field_type))

            self.models[model_name] = {
                "fields": fields,
                "relations": relations
            }

    def generate_graph(self, output_file="prisma_schema"):
        dot = Digraph(comment="Prisma Schema", format="png")

        # Add nodes
        for model, data in self.models.items():
            label = f"{model}|"

            for field_name, field_type in data["fields"]:
                label += f"{field_name}: {field_type}\\l"

            dot.node(model, shape="record", label=label)

        # Add edges
        for model, data in self.models.items():
            for field_name, target in data["relations"]:
                if target in self.models:
                    dot.edge(model, target, label=field_name)

        dot.render(output_file, view=True)


if __name__ == "__main__":
    schema_file = "./prisma/schema.prisma"  # change this path
    visualizer = PrismaVisualizer(schema_file)
    visualizer.parse_schema()
    visualizer.generate_graph()