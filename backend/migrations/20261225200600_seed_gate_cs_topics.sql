-- migrate:up

CREATE TEMP TABLE _cs_topic_seed (
    slug        TEXT NOT NULL,
    name        TEXT NOT NULL,
    parent_slug TEXT,
    depth       INT  NOT NULL
) ON COMMIT DROP;

INSERT INTO _cs_topic_seed (slug, name, parent_slug, depth) VALUES
('em',   'Engineering Mathematics', NULL, 1),
('dl',   'Digital Logic', NULL, 1),
('coa',  'Computer Organization and Architecture', NULL, 1),
('pds',  'Programming and Data Structures', NULL, 1),
('algo', 'Algorithms', NULL, 1),
('toc',  'Theory of Computation', NULL, 1),
('cd',   'Compiler Design', NULL, 1),
('os',   'Operating System', NULL, 1),
('db',   'Databases', NULL, 1),
('cn',   'Computer Networks', NULL, 1),
('ga',   'General Aptitude', NULL, 1),

('em-discrete-logic', 'Propositional and First Order Logic', 'em', 2),
('em-sets-relations-functions', 'Sets, Relations, Functions, Partial Orders and Lattices', 'em', 2),
('em-groups-monoids', 'Monoids and Groups', 'em', 2),
('em-graphs', 'Graph Theory: Connectivity, Matching and Colouring', 'em', 2),
('em-combinatorics', 'Combinatorics: Counting, Recurrence Relations and Generating Functions', 'em', 2),
('em-linear-algebra', 'Linear Algebra: Matrices, Determinants, Systems, Eigenvalues and LU Decomposition', 'em', 2),
('em-calculus', 'Calculus: Limits, Continuity, Differentiability, Maxima/Minima and Integration', 'em', 2),
('em-probability-stats', 'Probability and Statistics: Distributions, Expectation, Variance and Bayes Theorem', 'em', 2),

('dl-boolean-algebra', 'Boolean Algebra and Minimization', 'dl', 2),
('dl-combinational', 'Combinational Circuits', 'dl', 2),
('dl-sequential', 'Sequential Circuits', 'dl', 2),
('dl-number-representation', 'Number Representations and Computer Arithmetic', 'dl', 2),

('coa-instructions', 'Machine Instructions and Addressing Modes', 'coa', 2),
('coa-alu-datapath', 'ALU, Data-Path and Control Unit', 'coa', 2),
('coa-pipelining', 'Instruction Pipelining and Hazards', 'coa', 2),
('coa-memory-hierarchy', 'Memory Hierarchy: Cache, Main Memory and Secondary Storage', 'coa', 2),
('coa-io-interface', 'I/O Interface: Interrupt and DMA Mode', 'coa', 2),

('pds-c-programming', 'Programming in C: Pointers, Recursion and Scoping', 'pds', 2),
('pds-arrays-stacks-queues', 'Arrays, Stacks and Queues', 'pds', 2),
('pds-linked-lists', 'Linked Lists', 'pds', 2),
('pds-trees-bst', 'Trees and Binary Search Trees', 'pds', 2),
('pds-binary-heaps', 'Binary Heaps', 'pds', 2),
('pds-graphs', 'Graph Representations', 'pds', 2),

('algo-searching-sorting-hashing', 'Searching, Sorting and Hashing', 'algo', 2),
('algo-asymptotic-analysis', 'Asymptotic Time and Space Complexity', 'algo', 2),
('algo-greedy', 'Greedy Algorithms', 'algo', 2),
('algo-dynamic-programming', 'Dynamic Programming', 'algo', 2),
('algo-divide-conquer', 'Divide and Conquer', 'algo', 2),
('algo-graph-traversals', 'Graph Traversals, MST and Shortest Paths', 'algo', 2),
('algo-np-completeness', 'P, NP and NP-Completeness', 'algo', 2),

('toc-regular-languages', 'Regular Expressions and Finite Automata', 'toc', 2),
('toc-cfl-pda', 'Context-Free Grammars and Push-Down Automata', 'toc', 2),
('toc-pumping-lemma-closure', 'Regular and Context-Free Languages: Pumping Lemma and Closure Properties', 'toc', 2),
('toc-turing-undecidability', 'Turing Machines and Undecidability', 'toc', 2),

('cd-lexical-analysis', 'Lexical Analysis', 'cd', 2),
('cd-parsing', 'Parsing: LL, LR and Syntax-Directed Translation', 'cd', 2),
('cd-runtime-environments', 'Runtime Environments', 'cd', 2),
('cd-intermediate-code', 'Intermediate Code Generation', 'cd', 2),
('cd-optimization', 'Local Optimization, Data Flow Analysis and Liveness', 'cd', 2),

('os-system-calls-processes', 'System Calls, Processes, Threads and IPC', 'os', 2),
('os-concurrency-sync', 'Concurrency, Synchronization and Semaphores', 'os', 2),
('os-deadlock', 'Deadlocks', 'os', 2),
('os-cpu-scheduling', 'CPU and I/O Scheduling', 'os', 2),
('os-memory-virtual', 'Memory Management and Virtual Memory', 'os', 2),
('os-file-systems', 'File Systems and Disk Scheduling', 'os', 2),

('db-er-model', 'ER Model', 'db', 2),
('db-relational-algebra', 'Relational Algebra and Tuple Calculus', 'db', 2),
('db-sql', 'SQL', 'db', 2),
('db-normal-forms', 'Integrity Constraints and Normal Forms', 'db', 2),
('db-file-indexing', 'File Organization and Indexing: B and B+ Trees', 'db', 2),
('db-transactions', 'Transactions and Concurrency Control', 'db', 2),

('cn-layering-switching', 'Layering Principles and Switching', 'cn', 2),
('cn-data-link', 'Data Link Layer: Framing, Error Detection, MAC and Ethernet', 'cn', 2),
('cn-routing-ip', 'Network Layer: IPv4, CIDR, Fragmentation, NAT and Routing Algorithms', 'cn', 2),
('cn-transport', 'Transport Layer: Flow Control, Congestion Control, TCP and UDP', 'cn', 2),
('cn-application', 'Application Layer: DNS, SMTP, HTTP, FTP and Email', 'cn', 2),

('ga-verbal', 'Verbal Aptitude', 'ga', 2),
('ga-quant', 'Quantitative Aptitude', 'ga', 2),
('ga-analytical', 'Analytical Aptitude', 'ga', 2),
('ga-spatial', 'Spatial Aptitude', 'ga', 2),

('ga-grammar-vocab', 'Grammar and Vocabulary', 'ga-verbal', 3),
('ga-reading-comprehension', 'Reading Comprehension', 'ga-verbal', 3),
('ga-sentence-ordering', 'Narrative Sequencing', 'ga-verbal', 3),
('ga-data-interpretation', 'Data Interpretation', 'ga-quant', 3),
('ga-numerical-computation', 'Numerical Computation and Estimation', 'ga-quant', 3),
('ga-mensuration-geometry', 'Mensuration and Geometry', 'ga-quant', 3),
('ga-stats-probability', 'Elementary Statistics and Probability', 'ga-quant', 3),
('ga-logical-reasoning', 'Logical Reasoning: Deduction and Induction', 'ga-analytical', 3),
('ga-analogy', 'Analogy', 'ga-analytical', 3),
('ga-numerical-reasoning', 'Numerical Relations and Reasoning', 'ga-analytical', 3),
('ga-shape-transformation', 'Transformation of Shapes', 'ga-spatial', 3),
('ga-paper-folding-cutting', 'Paper Folding and Cutting', 'ga-spatial', 3),
('ga-patterns', 'Patterns in 2D and 3D', 'ga-spatial', 3);

DO $$
DECLARE
    d INT;
BEGIN
    FOR d IN 1..3 LOOP
        INSERT INTO topics (exam, name, slug, parent_id)
        SELECT 'GATE_CS', s.name, s.slug, p.id
        FROM _cs_topic_seed s
        LEFT JOIN topics p
               ON p.exam = 'GATE_CS' AND p.slug = s.parent_slug
        WHERE s.depth = d
        ON CONFLICT DO NOTHING;
    END LOOP;
END
$$;

-- migrate:down

DELETE FROM topics WHERE exam = 'GATE_CS';

