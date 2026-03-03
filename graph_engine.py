import networkx as nx

class GraphEngine:
    def __init__(self):
        self.G = nx.MultiDiGraph()
    
    def build_graph(self, df):
        self.G.clear()
        for _, row in df.iterrows():
            self.G.add_edge(row["from_account"], row["to_account"],
                            amount=row["amount"],
                            channel=row["channel"],
                            time=row["timestamp"])
    
    def detect_mules(self):
        suspicious = []
        for edge in self.G.edges(data=True):
            if edge[2]["amount"] > 20000 and self.G.out_degree(edge[0]) > 3:
                suspicious.append(edge[0])
        
        if len(suspicious) > 0:
            return suspicious[:5], 0.89
        return [], 0.0