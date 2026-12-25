-- migrate:up

CREATE UNIQUE INDEX IF NOT EXISTS topics_exam_slug_uniq ON topics (exam, slug);

CREATE TEMP TABLE _topic_seed (
    slug        TEXT NOT NULL,
    name        TEXT NOT NULL,
    parent_slug TEXT,
    depth       INT  NOT NULL
) ON COMMIT DROP;

INSERT INTO _topic_seed (slug, name, parent_slug, depth) VALUES
('prob', 'Probability and Statistics', NULL, 1),
('la',   'Linear Algebra', NULL, 1),
('calc', 'Calculus and Optimization', NULL, 1),
('dsa',  'Programming, Data Structures and Algorithms', NULL, 1),
('db',   'Database Management and Warehousing', NULL, 1),
('ml',   'Machine Learning', NULL, 1),
('ai',   'Artificial Intelligence', NULL, 1),
('ga',   'General Aptitude', NULL, 1),

('prob-counting', 'Counting: Permutations and Combinations', 'prob', 2),
('prob-basics', 'Probability Basics, Axioms and Events', 'prob', 2),
('prob-conditional-bayes', 'Marginal, Joint, Conditional Probability and Bayes Theorem', 'prob', 2),
('prob-descriptive-stats', 'Mean, Median, Mode and Standard Deviation', 'prob', 2),
('prob-correlation-covariance', 'Correlation and Covariance', 'prob', 2),
('prob-discrete-rv', 'Discrete Random Variables and PMF', 'prob', 2),
('prob-expectation-variance', 'Expectation, Variance and Conditional Expectation', 'prob', 2),
('prob-discrete-distributions', 'Discrete Distributions: Uniform, Bernoulli, Binomial, Poisson', 'prob', 2),
('prob-continuous-rv', 'Continuous Random Variables, PDF and CDF', 'prob', 2),
('prob-continuous-distributions', 'Continuous Distributions: Uniform, Exponential, Normal, t, Chi-Squared', 'prob', 2),
('prob-joint-conditional-pdf', 'Joint and Conditional PDF', 'prob', 2),
('prob-clt', 'Central Limit Theorem', 'prob', 2),
('prob-confidence-intervals', 'Confidence Intervals', 'prob', 2),
('prob-hypothesis-testing', 'Hypothesis Testing: z-test, t-test, Chi-Squared Test', 'prob', 2),

('la-vector-spaces', 'Vector Spaces and Subspaces', 'la', 2),
('la-independence', 'Linear Dependence and Independence', 'la', 2),
('la-special-matrices', 'Matrices: Projection, Orthogonal, Idempotent, Partition', 'la', 2),
('la-quadratic-forms', 'Quadratic Forms', 'la', 2),
('la-linear-systems', 'Systems of Linear Equations and Gaussian Elimination', 'la', 2),
('la-det-rank-nullity', 'Determinant, Rank and Nullity', 'la', 2),
('la-eigen', 'Eigenvalues and Eigenvectors', 'la', 2),
('la-projections', 'Projections', 'la', 2),
('la-decompositions', 'LU Decomposition and Singular Value Decomposition', 'la', 2),

('calc-limits-continuity', 'Limits, Continuity and Differentiability', 'calc', 2),
('calc-taylor', 'Taylor Series', 'calc', 2),
('calc-extrema', 'Maxima and Minima', 'calc', 2),
('calc-optimization', 'Single-Variable Optimization', 'calc', 2),

('dsa-python', 'Programming in Python', 'dsa', 2),
('dsa-stacks-queues', 'Stacks and Queues', 'dsa', 2),
('dsa-linked-lists', 'Linked Lists', 'dsa', 2),
('dsa-trees', 'Trees', 'dsa', 2),
('dsa-hash-tables', 'Hash Tables', 'dsa', 2),
('dsa-searching', 'Linear Search and Binary Search', 'dsa', 2),
('dsa-basic-sorting', 'Selection, Bubble and Insertion Sort', 'dsa', 2),
('dsa-divide-conquer', 'Divide and Conquer: Mergesort and Quicksort', 'dsa', 2),
('dsa-graph-basics', 'Introduction to Graph Theory', 'dsa', 2),
('dsa-graph-algorithms', 'Graph Traversals and Shortest Path', 'dsa', 2),
('dsa-complexity', 'Algorithm Analysis and Complexity', 'dsa', 2),

('db-er-model', 'ER Model', 'db', 2),
('db-relational-algebra', 'Relational Model and Relational Algebra', 'db', 2),
('db-tuple-calculus', 'Tuple Calculus', 'db', 2),
('db-sql', 'SQL', 'db', 2),
('db-integrity-constraints', 'Integrity Constraints', 'db', 2),
('db-normal-forms', 'Normal Forms', 'db', 2),
('db-file-indexing', 'File Organization and Indexing', 'db', 2),
('db-data-transformation', 'Data Types and Transformation: Normalization, Discretization, Sampling, Compression', 'db', 2),
('db-warehouse-modelling', 'Data Warehouse Modelling: Schemas, Concept Hierarchies, Measures', 'db', 2),

('ml-supervised', 'Supervised Learning', 'ml', 2),
('ml-unsupervised', 'Unsupervised Learning', 'ml', 2),

('ai-search', 'Search', 'ai', 2),
('ai-logic', 'Logic', 'ai', 2),
('ai-uncertainty', 'Reasoning Under Uncertainty', 'ai', 2),

('ga-verbal', 'Verbal Aptitude', 'ga', 2),
('ga-quant', 'Quantitative Aptitude', 'ga', 2),
('ga-analytical', 'Analytical Aptitude', 'ga', 2),
('ga-spatial', 'Spatial Aptitude', 'ga', 2),

('ml-linear-regression', 'Simple and Multiple Linear Regression', 'ml-supervised', 3),
('ml-ridge-regression', 'Ridge Regression', 'ml-supervised', 3),
('ml-logistic-regression', 'Logistic Regression', 'ml-supervised', 3),
('ml-knn', 'k-Nearest Neighbour', 'ml-supervised', 3),
('ml-naive-bayes', 'Naive Bayes Classifier', 'ml-supervised', 3),
('ml-lda', 'Linear Discriminant Analysis', 'ml-supervised', 3),
('ml-svm', 'Support Vector Machine', 'ml-supervised', 3),
('ml-decision-trees', 'Decision Trees', 'ml-supervised', 3),
('ml-bias-variance', 'Bias-Variance Trade-off', 'ml-supervised', 3),
('ml-cross-validation', 'Cross-Validation: LOO and k-Fold', 'ml-supervised', 3),
('ml-neural-networks', 'Multi-Layer Perceptron and Feed-Forward Neural Networks', 'ml-supervised', 3),
('ml-kmeans', 'k-Means and k-Medoid Clustering', 'ml-unsupervised', 3),
('ml-hierarchical-clustering', 'Hierarchical Clustering: Top-Down, Bottom-Up, Linkage', 'ml-unsupervised', 3),
('ml-pca', 'Dimensionality Reduction and PCA', 'ml-unsupervised', 3),

('ai-search-uninformed', 'Uninformed Search', 'ai-search', 3),
('ai-search-informed', 'Informed Search', 'ai-search', 3),
('ai-search-adversarial', 'Adversarial Search', 'ai-search', 3),
('ai-logic-propositional', 'Propositional Logic', 'ai-logic', 3),
('ai-logic-predicate', 'Predicate Logic', 'ai-logic', 3),
('ai-conditional-independence', 'Conditional Independence Representation', 'ai-uncertainty', 3),
('ai-exact-inference', 'Exact Inference: Variable Elimination', 'ai-uncertainty', 3),
('ai-approximate-inference', 'Approximate Inference: Sampling', 'ai-uncertainty', 3),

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
        SELECT 'GATE_DA', s.name, s.slug, p.id
        FROM _topic_seed s
        LEFT JOIN topics p
               ON p.exam = 'GATE_DA' AND p.slug = s.parent_slug
        WHERE s.depth = d
        ON CONFLICT DO NOTHING;
    END LOOP;
END
$$;

-- migrate:down

DELETE FROM topics WHERE exam = 'GATE_DA';
DROP INDEX IF EXISTS topics_exam_slug_uniq;

