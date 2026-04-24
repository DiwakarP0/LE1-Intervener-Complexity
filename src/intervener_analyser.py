"""
intervener_analyser.py
======================
Standalone module for computing intervener complexity features
from a Universal Dependencies dependency tree.

Usage
-----
    from intervener_analyser import IntervenorAnalyser
    import networkx as nx

    tree = nx.DiGraph()
    # ... build tree from CoNLL-U data ...
    analyser = IntervenorAnalyser(tree)
    record = analyser.edge_record((1, 5))

Tree format
-----------
- Node 0  : abstract root (added externally)
- Nodes 1+ : real word positions (integer linear index)
- Each node carries attributes: upostag, head, deprel, form
- Edges (h → d) represent head-to-dependent relations

Reference
---------
    LE1: Empirical Distribution of Intervener Complexity
    CGS410 — Language in the Mind and Machines
    Authors: Diwakar Prajapati (220382), Rohit Kumar (220912)
"""

import networkx as nx


class IntervenorAnalyser:
    """
    Wraps a single dependency tree (NetworkX DiGraph) and
    exposes all intervener-complexity metrics for any edge.
    """

    def __init__(self, tree: nx.DiGraph):
        """
        Parameters
        ----------
        tree : nx.DiGraph
            Directed dependency tree. Node 0 = abstract root.
            Nodes 1..n = word positions (integer linear index).
        """
        self.tree = tree
        self.root = 0
        # Pre-sort real nodes once for efficiency
        self._real_nodes = sorted(n for n in tree.nodes if n != 0)

    # ------------------------------------------------------------------
    # PRIVATE HELPERS
    # ------------------------------------------------------------------

    def _nodes_between(self, pos_a: int, pos_b: int) -> list:
        """
        Return all real node IDs strictly between positions pos_a and pos_b.

        Parameters
        ----------
        pos_a, pos_b : int  (order does not matter)

        Returns
        -------
        list of int
        """
        lo, hi = min(pos_a, pos_b), max(pos_a, pos_b)
        return [n for n in self._real_nodes if lo < n < hi]

    # ------------------------------------------------------------------
    # PUBLIC FEATURE METHODS
    # ------------------------------------------------------------------

    def intervener_pos_tags(self, edge: tuple) -> list:
        """
        Return the UPOS tag of every node linearly between head and dependent.

        Parameters
        ----------
        edge : (head_node, dep_node)

        Returns
        -------
        list of str, e.g. ['NOUN', 'ADV', 'VERB']
        """
        between = self._nodes_between(edge[0], edge[1])
        return [
            self.tree.nodes[n].get('upostag', 'X')
            for n in between
        ]

    def intervener_arities(self, edge: tuple) -> list:
        """
        Return (UPOS, arity) for each intervener.
        Arity = out-degree in the dependency tree = number of own dependents.

        Returns
        -------
        list of (str, int), e.g. [('NOUN', 2), ('ADV', 0)]
        """
        between = self._nodes_between(edge[0], edge[1])
        return [
            (self.tree.nodes[n].get('upostag', 'X'), self.tree.out_degree(n))
            for n in between
        ]

    def intervener_modification_targets(self, edge: tuple) -> list:
        """
        For each intervener, determine what it syntactically modifies:
          - 'HEAD'      : intervener's own head == dependency head
          - 'DEPENDENT' : intervener's own head == dependency dependent
          - 'EXTERNAL'  : intervener's own head is outside this dependency

        Returns
        -------
        list of (UPOS str, target str)
        """
        dep_head, dep_dep = edge[0], edge[1]
        result = []
        for n in self._nodes_between(dep_head, dep_dep):
            own_head = self.tree.nodes[n].get('head', -1)
            pos = self.tree.nodes[n].get('upostag', 'X')
            if own_head == dep_head:
                target = 'HEAD'
            elif own_head == dep_dep:
                target = 'DEPENDENT'
            else:
                target = 'EXTERNAL'
            result.append((pos, target))
        return result

    def intervener_phrase_lengths(self, edge: tuple) -> list:
        """
        For each intervener, compute the linear span of its subtree.

        phrase_length(n) = max(positions in subtree of n) - min(positions) + 1
        phrase_length = 1 means the intervener is a bare leaf with no children.

        Returns
        -------
        list of (UPOS str, phrase_length int)
        """
        result = []
        for n in self._nodes_between(edge[0], edge[1]):
            pos = self.tree.nodes[n].get('upostag', 'X')
            try:
                desc = nx.descendants(self.tree, n)
            except Exception:
                desc = set()
            positions = [n] + [d for d in desc if d != 0]
            phrase_len = (max(positions) - min(positions) + 1) if len(positions) > 1 else 1
            result.append((pos, phrase_len))
        return result

    def dependency_distance(self, edge: tuple) -> int:
        """
        Number of words strictly between head and dependent.
        """
        return len(self._nodes_between(edge[0], edge[1]))

    def dependency_direction(self, edge: tuple) -> str:
        """
        'LR' if head precedes dependent, 'RL' otherwise.
        """
        return 'RL' if edge[0] > edge[1] else 'LR'

    def is_projective(self, edge: tuple) -> bool:
        """
        True if every node between head and dependent is dominated by the head.
        (Non-projectivity indicates a crossing dependency arc.)
        """
        between = self._nodes_between(edge[0], edge[1])
        if not between:
            return True
        head_descendants = nx.descendants(self.tree, edge[0])
        return all(n in head_descendants for n in between)

    def edge_record(self, edge: tuple) -> dict:
        """
        Compute and return all features for a single dependency edge.

        Parameters
        ----------
        edge : (head_node, dep_node)

        Returns
        -------
        dict with keys:
            head_node, dep_node, head_pos, dep_pos, dep_rel,
            direction, dep_distance, is_projective, n_interveners,
            intervener_pos_list, intervener_arities,
            intervener_pos_arity, modification_targets, phrase_lengths
        """
        head, dep = edge
        head_pos = self.tree.nodes[head].get('upostag', 'X')
        dep_pos  = self.tree.nodes[dep].get('upostag', 'X')
        dep_rel  = self.tree.nodes[dep].get('deprel',  'X')

        pos_tags    = self.intervener_pos_tags(edge)
        arities     = self.intervener_arities(edge)
        targets     = self.intervener_modification_targets(edge)
        phrase_lens = self.intervener_phrase_lengths(edge)

        return {
            'head_node':            head,
            'dep_node':             dep,
            'head_pos':             head_pos,
            'dep_pos':              dep_pos,
            'dep_rel':              dep_rel,
            'direction':            self.dependency_direction(edge),
            'dep_distance':         self.dependency_distance(edge),
            'is_projective':        int(self.is_projective(edge)),
            'n_interveners':        len(pos_tags),
            'intervener_pos_list':  pos_tags,
            'intervener_arities':   [a for _, a in arities],
            'intervener_pos_arity': arities,
            'modification_targets': targets,
            'phrase_lengths':       phrase_lens,
        }


# ------------------------------------------------------------------
# HELPER: Build tree from a parsed CoNLL-U sentence
# ------------------------------------------------------------------

def build_tree_from_sentence(sentence) -> nx.DiGraph:
    """
    Build a NetworkX DiGraph from one parsed CoNLL-U sentence object.
    (Works with the `conllu` Python package.)

    Punctuation tokens (deprel == 'punct') are excluded.
    Multi-word tokens (non-integer IDs) are skipped.

    Parameters
    ----------
    sentence : conllu.models.TokenList

    Returns
    -------
    nx.DiGraph
    """
    tree = nx.DiGraph()
    ROOT = 0
    tree.add_node(ROOT)

    for token in sentence:
        entry = dict(token.items())
        tid = entry.get('id')
        if not isinstance(tid, int):
            continue
        if entry.get('deprel') == 'punct':
            continue
        tree.add_node(
            tid,
            form    = entry.get('form',   '_'),
            upostag = entry.get('upos',   'X'),
            head    = entry.get('head',    0),
            deprel  = entry.get('deprel', '_'),
            feats   = entry.get('feats'),
        )

    for node in list(tree.nodes):
        if node == ROOT:
            continue
        head = tree.nodes[node].get('head', 0)
        if tree.has_node(head):
            tree.add_edge(head, node)

    return tree
