import json
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.pyplot import figure

# 解析依赖关系数据，提取包名和版本
def parse_dependencies(data):
    packages = {}
    edges = []
    
    for dep in data:
        ref = dep['ref']
        # 提取包名和版本
        parts = ref.split('@')
        if len(parts) < 2:
            continue
            
        version = parts[1].split('?')[0]
        name_parts = parts[0].split('/')
        name = name_parts[-1] if name_parts else ref
        
        packages[ref] = (name, version)
        
        # 添加依赖关系
        for dependency in dep.get('dependsOn', []):
            edges.append((ref, dependency))
    
    return packages, edges

# 构建依赖图
def build_graph(packages, edges):
    G = nx.DiGraph()
    
    # 添加节点
    for ref, (name, version) in packages.items():
        G.add_node(ref, label=f"{name}\n{version}")
    
    # 添加边
    for edge in edges:
        G.add_edge(edge[0], edge[1])
    
    return G

# 绘制依赖图
def draw_graph(G, packages):
    figure(figsize=(15, 10), dpi=80)
    
    # 计算节点位置
    pos = nx.spring_layout(G, k=0.3, iterations=50)
    
    # 节点样式
    node_labels = {ref: data['label'] for ref, data in G.nodes(data=True)}
    node_sizes = [2000 if len(G.out_edges(ref)) > 0 else 1000 for ref in G.nodes()]
    node_colors = ['#ff9999' if len(G.out_edges(ref)) > 0 else '#99ccff' for ref in G.nodes()]
    
    # 边样式
    edge_widths = [1.0 for _ in G.edges()]
    edge_colors = ['#999999' for _ in G.edges()]
    
    # 绘制节点和边
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color=node_colors, alpha=0.8)
    nx.draw_networkx_edges(G, pos, width=edge_widths, edge_color=edge_colors, 
                           arrowstyle='->', arrowsize=15, alpha=0.6)
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=9, font_family='sans-serif')
    
    plt.axis('off')
    plt.title('依赖关系图', fontsize=15)
    plt.tight_layout()
    plt.savefig('dependency_graph.png', format='PNG', dpi=300)
    plt.show()

# 主函数
def main():
    # 你的依赖关系数据
    dependency_data = [
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-bom@3.14.0?type=pom",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-parent@3.14.0?type=pom",
            "dependsOn": [
                "pkg:maven/com.google.protobuf/protobuf-javalite@3.14.0?type=bundle",
                "pkg:maven/com.google.protobuf/protobuf-java@3.14.0?type=bundle",
                "pkg:maven/com.google.protobuf/protobuf-java-util@3.14.0?type=bundle"
            ]
        },
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-javalite@3.14.0?type=bundle",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-java@3.14.0?type=bundle",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-java-util@3.14.0?type=bundle",
            "dependsOn": [
                "pkg:maven/com.google.protobuf/protobuf-java@3.14.0?type=jar",
                "pkg:maven/com.google.guava/guava@29.0-android?type=jar",
                "pkg:maven/com.google.errorprone/error_prone_annotations@2.3.4?type=jar",
                "pkg:maven/com.google.code.gson/gson@2.8.6?type=jar"
            ]
        },
        {
            "ref": "pkg:maven/com.google.protobuf/protobuf-java@3.14.0?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.guava/guava@29.0-android?type=jar",
            "dependsOn": [
                "pkg:maven/com.google.guava/failureaccess@1.0.1?type=jar",
                "pkg:maven/com.google.guava/listenablefuture@9999.0-empty-to-avoid-conflict-with-guava?type=jar",
                "pkg:maven/com.google.code.findbugs/jsr305@3.0.2?type=jar",
                "pkg:maven/org.checkerframework/checker-compat-qual@2.5.5?type=jar",
                "pkg:maven/com.google.errorprone/error_prone_annotations@2.3.4?type=jar",
                "pkg:maven/com.google.j2objc/j2objc-annotations@1.3?type=jar"
            ]
        },
        {
            "ref": "pkg:maven/com.google.guava/failureaccess@1.0.1?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.guava/listenablefuture@9999.0-empty-to-avoid-conflict-with-guava?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.code.findbugs/jsr305@3.0.2?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/org.checkerframework/checker-compat-qual@2.5.5?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.errorprone/error_prone_annotations@2.3.4?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.j2objc/j2objc-annotations@1.3?type=jar",
            "dependsOn": []
        },
        {
            "ref": "pkg:maven/com.google.code.gson/gson@2.8.6?type=jar",
            "dependsOn": []
        }
    ]
    
    # 解析依赖关系
    packages, edges = parse_dependencies(dependency_data)
    
    # 构建图
    G = build_graph(packages, edges)
    
    # 绘制图
    draw_graph(G, packages)
    
    # 输出一些统计信息
    print(f"总共有 {len(packages)} 个软件包")
    print(f"总共有 {len(edges)} 个依赖关系")
    
    # 找出顶级依赖（没有入边的节点）
    top_level_deps = [node for node in G.nodes() if G.in_degree(node) == 0]
    print("\n顶级依赖:")
    for dep in top_level_deps:
        name, version = packages[dep]
        print(f"- {name} {version}")

if __name__ == "__main__":
    main()    