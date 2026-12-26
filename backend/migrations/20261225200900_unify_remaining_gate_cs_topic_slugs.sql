-- migrate:up

UPDATE topics SET slug = 'dsa-linked-lists', name = 'Linked Lists'
WHERE exam = 'GATE_CS' AND slug = 'pds-linked-lists';

UPDATE topics SET slug = 'dsa-stacks-queues', name = 'Arrays, Stacks and Queues'
WHERE exam = 'GATE_CS' AND slug = 'pds-arrays-stacks-queues';

UPDATE topics SET slug = 'dsa-trees', name = 'Trees and Binary Search Trees'
WHERE exam = 'GATE_CS' AND slug = 'pds-trees-bst';

UPDATE topics SET slug = 'dsa-divide-conquer', name = 'Divide and Conquer'
WHERE exam = 'GATE_CS' AND slug = 'algo-divide-conquer';

UPDATE topics SET slug = 'dsa-graph-algorithms', name = 'Graph Traversals, MST and Shortest Paths'
WHERE exam = 'GATE_CS' AND slug = 'algo-graph-traversals';

UPDATE topics SET slug = 'dsa-complexity', name = 'Algorithm Analysis and Complexity'
WHERE exam = 'GATE_CS' AND slug = 'algo-asymptotic-analysis';

UPDATE topics SET slug = 'dsa-graph-basics', name = 'Graph Theory: Connectivity, Matching and Colouring'
WHERE exam = 'GATE_CS' AND slug = 'em-graphs';

UPDATE topics SET slug = 'prob-counting', name = 'Combinatorics: Counting, Recurrence Relations and Generating Functions'
WHERE exam = 'GATE_CS' AND slug = 'em-combinatorics';

UPDATE topics SET slug = 'ai-logic', name = 'Propositional and First Order Logic'
WHERE exam = 'GATE_CS' AND slug = 'em-discrete-logic';

INSERT INTO topics (exam, name, slug, parent_id)
SELECT 'GATE_CS', v.name, v.slug, p.id
FROM topics p
CROSS JOIN (VALUES
    ('dsa-searching', 'Linear Search and Binary Search'),
    ('dsa-basic-sorting', 'Selection, Bubble and Insertion Sort'),
    ('dsa-hash-tables', 'Hash Tables')
) AS v(slug, name)
WHERE p.exam = 'GATE_CS' AND p.slug = 'algo'
ON CONFLICT DO NOTHING;

DELETE FROM topics
WHERE exam = 'GATE_CS' AND slug = 'algo-searching-sorting-hashing';

INSERT INTO topics (exam, name, slug, parent_id)
SELECT 'GATE_CS', v.name, v.slug, p.id
FROM topics p
CROSS JOIN (VALUES
    ('db-integrity-constraints', 'Integrity Constraints'),
    ('db-tuple-calculus', 'Tuple Calculus')
) AS v(slug, name)
WHERE p.exam = 'GATE_CS' AND p.slug = 'db'
ON CONFLICT DO NOTHING;

-- migrate:down

DELETE FROM topics
WHERE exam = 'GATE_CS' AND slug IN (
    'dsa-searching', 'dsa-basic-sorting', 'dsa-hash-tables',
    'db-integrity-constraints', 'db-tuple-calculus'
);

INSERT INTO topics (exam, name, slug, parent_id)
SELECT 'GATE_CS', 'Searching, Sorting and Hashing', 'algo-searching-sorting-hashing', p.id
FROM topics p
WHERE p.exam = 'GATE_CS' AND p.slug = 'algo'
ON CONFLICT DO NOTHING;

UPDATE topics SET slug = 'em-discrete-logic', name = 'Propositional and First Order Logic'
WHERE exam = 'GATE_CS' AND slug = 'ai-logic';

UPDATE topics SET slug = 'em-combinatorics', name = 'Combinatorics: Counting, Recurrence Relations and Generating Functions'
WHERE exam = 'GATE_CS' AND slug = 'prob-counting';

UPDATE topics SET slug = 'em-graphs', name = 'Graph Theory: Connectivity, Matching and Colouring'
WHERE exam = 'GATE_CS' AND slug = 'dsa-graph-basics';

UPDATE topics SET slug = 'algo-asymptotic-analysis', name = 'Asymptotic Time and Space Complexity'
WHERE exam = 'GATE_CS' AND slug = 'dsa-complexity';

UPDATE topics SET slug = 'algo-graph-traversals', name = 'Graph Traversals, MST and Shortest Paths'
WHERE exam = 'GATE_CS' AND slug = 'dsa-graph-algorithms';

UPDATE topics SET slug = 'algo-divide-conquer', name = 'Divide and Conquer'
WHERE exam = 'GATE_CS' AND slug = 'dsa-divide-conquer';

UPDATE topics SET slug = 'pds-trees-bst', name = 'Trees and Binary Search Trees'
WHERE exam = 'GATE_CS' AND slug = 'dsa-trees';

UPDATE topics SET slug = 'pds-arrays-stacks-queues', name = 'Arrays, Stacks and Queues'
WHERE exam = 'GATE_CS' AND slug = 'dsa-stacks-queues';

UPDATE topics SET slug = 'pds-linked-lists', name = 'Linked Lists'
WHERE exam = 'GATE_CS' AND slug = 'dsa-linked-lists';

