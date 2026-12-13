-- ============================================================================
-- Base scolaire fictive pour démonstration DataSearch
-- Cahier de cadrage, chapitre 14.2 (Base de démonstration)
-- ============================================================================

-- Suppression des tables si elles existent (dans l'ordre des dépendances)
DROP TABLE IF EXISTS resultats_academiques CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
DROP TABLE IF EXISTS paiements CASCADE;
DROP TABLE IF EXISTS eleves CASCADE;
DROP TABLE IF EXISTS classes CASCADE;

-- ============================================================================
-- Table : classes
-- ============================================================================
CREATE TABLE classes (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(20) NOT NULL UNIQUE,
    niveau VARCHAR(20) NOT NULL,
    annee_scolaire VARCHAR(10) NOT NULL
);

INSERT INTO classes (nom, niveau, annee_scolaire) VALUES
('6A', 'Sixième', '2024-2025'),
('6B', 'Sixième', '2024-2025'),
('5A', 'Cinquième', '2024-2025'),
('5B', 'Cinquième', '2024-2025'),
('4A', 'Quatrième', '2024-2025'),
('4B', 'Quatrième', '2024-2025'),
('3A', 'Troisième', '2024-2025'),
('3B', 'Troisième', '2024-2025'),
('2A', 'Seconde', '2024-2025'),
('2B', 'Seconde', '2024-2025'),
('1A', 'Première', '2024-2025'),
('1B', 'Première', '2024-2025'),
('TLA', 'Terminale A', '2024-2025'),
('TLB', 'Terminale B', '2024-2025');

-- ============================================================================
-- Table : eleves
-- ============================================================================
CREATE TABLE eleves (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(50) NOT NULL,
    prenom VARCHAR(50) NOT NULL,
    date_naissance DATE NOT NULL,
    classe_id INTEGER REFERENCES classes(id),
    date_inscription DATE NOT NULL,
    statut VARCHAR(20) DEFAULT 'actif' CHECK (statut IN ('actif', 'inactif', 'exclu'))
);

INSERT INTO eleves (nom, prenom, date_naissance, classe_id, date_inscription, statut) VALUES
-- 6A
('Dupont', 'Alice', '2013-05-12', 1, '2024-09-01', 'actif'),
('Martin', 'Lucas', '2013-08-20', 1, '2024-09-01', 'actif'),
('Petit', 'Chloé', '2013-11-03', 1, '2024-09-01', 'actif'),
('Robert', 'Hugo', '2013-02-15', 1, '2024-09-01', 'actif'),
-- 6B
('Bernard', 'Emma', '2013-07-28', 2, '2024-09-01', 'actif'),
('Thomas', 'Noah', '2013-04-10', 2, '2024-09-01', 'actif'),
-- 5A
('Petit', 'Inès', '2012-09-15', 3, '2024-09-01', 'actif'),
('Durand', 'Théo', '2012-12-05', 3, '2024-09-01', 'actif'),
('Leroy', 'Jade', '2012-06-22', 3, '2024-09-01', 'actif'),
-- 5B
('Moreau', 'Hugo', '2012-03-18', 4, '2024-09-01', 'actif'),
('Simon', 'Léa', '2012-10-30', 4, '2024-09-01', 'actif'),
-- 4A
('Laurent', 'Tom', '2011-08-14', 5, '2024-09-01', 'actif'),
('Michel', 'Anna', '2011-05-07', 5, '2024-09-01', 'actif'),
-- 4B
('Garcia', 'Jules', '2011-11-25', 6, '2024-09-01', 'actif'),
('David', 'Mia', '2011-01-09', 6, '2024-09-01', 'actif'),
-- 3A
('Roux', 'Louis', '2010-07-03', 7, '2024-09-01', 'actif'),
('Vincent', 'Ella', '2010-10-12', 7, '2024-09-01', 'actif'),
-- 3B
('Fournier', 'Hugo', '2010-02-20', 8, '2024-09-01', 'actif'),
('Morel', 'Chloé', '2010-09-08', 8, '2024-09-01', 'actif'),
-- 2A
('Girard', 'Arthur', '2009-06-15', 9, '2024-09-01', 'actif'),
('Bonnet', 'Lina', '2009-03-22', 9, '2024-09-01', 'actif'),
-- 2B
('Fabre', 'Hugo', '2009-12-10', 10, '2024-09-01', 'actif'),
('Chevalier', 'Zoé', '2009-08-05', 10, '2024-09-01', 'actif'),
-- 1A
('Rousseau', 'Gabriel', '2008-11-18', 11, '2024-09-01', 'actif'),
('Nicolas', 'Alice', '2008-07-14', 11, '2024-09-01', 'actif'),
-- 1B
('Moulin', 'Hugo', '2008-04-25', 12, '2024-09-01', 'actif'),
('Clement', 'Emma', '2008-12-30', 12, '2024-09-01', 'actif'),
-- TLA
('Leroux', 'Thomas', '2007-09-10', 13, '2024-09-01', 'actif'),
('Garnier', 'Clara', '2007-06-05', 13, '2024-09-01', 'actif'),
-- TLB
('Fabre', 'Maxime', '2007-03-22', 14, '2024-09-01', 'actif'),
('Blanc', 'Jade', '2007-01-15', 14, '2024-09-01', 'actif');

-- ============================================================================
-- Table : sessions
-- Représente les sessions (semestres ou trimestres)
-- ============================================================================
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(30) NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    annee_scolaire VARCHAR(10) NOT NULL,
    est_derniere BOOLEAN DEFAULT FALSE
);

INSERT INTO sessions (nom, date_debut, date_fin, annee_scolaire, est_derniere) VALUES
('Semestre 1 2023-2024', '2023-09-01', '2024-01-31', '2023-2024', FALSE),
('Semestre 2 2023-2024', '2024-02-01', '2024-06-30', '2023-2024', TRUE),
('Semestre 1 2024-2025', '2024-09-01', '2025-01-31', '2024-2025', FALSE),
('Semestre 2 2024-2025', '2025-02-01', '2025-06-30', '2024-2025', FALSE);

-- ============================================================================
-- Table : paiements
-- Paiements de scolarité des élèves
-- ============================================================================
CREATE TABLE paiements (
    id SERIAL PRIMARY KEY,
    eleve_id INTEGER NOT NULL REFERENCES eleves(id),
    montant NUMERIC(10, 2) NOT NULL,
    date_paiement DATE NOT NULL,
    statut VARCHAR(20) NOT NULL CHECK (statut IN ('payé', 'impayé', 'partiel')),
    session_id INTEGER REFERENCES sessions(id),
    mois_concerne VARCHAR(20)
);

-- Paiements du semestre 2 2023-2024 (dernier semestre précédent)
-- Élèves à jour (statut 'payé')
INSERT INTO paiements (eleve_id, montant, date_paiement, statut, session_id, mois_concerne) VALUES
(1, 450.00, '2024-05-15', 'payé', 2, 'mai'),
(2, 450.00, '2024-05-10', 'payé', 2, 'mai'),
(3, 450.00, '2024-05-20', 'payé', 2, 'mai'),
(4, 450.00, '2024-05-12', 'payé', 2, 'mai'),
(5, 450.00, '2024-05-05', 'payé', 2, 'mai'),
(6, 450.00, '2024-05-18', 'payé', 2, 'mai'),
(7, 450.00, '2024-05-14', 'payé', 2, 'mai'),
(8, 450.00, '2024-05-08', 'payé', 2, 'mai'),
(9, 450.00, '2024-05-22', 'payé', 2, 'mai'),
(10, 450.00, '2024-05-16', 'payé', 2, 'mai'),
(11, 450.00, '2024-05-11', 'payé', 2, 'mai'),
(12, 450.00, '2024-05-19', 'payé', 2, 'mai'),
(13, 450.00, '2024-05-13', 'payé', 2, 'mai'),
(14, 450.00, '2024-05-07', 'payé', 2, 'mai'),
(15, 450.00, '2024-05-21', 'payé', 2, 'mai'),
(16, 450.00, '2024-05-09', 'payé', 2, 'mai'),
(17, 450.00, '2024-05-17', 'payé', 2, 'mai'),
(18, 450.00, '2024-05-03', 'payé', 2, 'mai'),
(19, 450.00, '2024-05-15', 'payé', 2, 'mai'),
(20, 450.00, '2024-05-10', 'payé', 2, 'mai'),
-- Élèves partiellement payés ou impayés
(21, 200.00, '2024-05-25', 'partiel', 2, 'mai'),
(22, 0.00, NULL, 'impayé', 2, 'mai'),
(23, 450.00, '2024-04-20', 'payé', 2, 'avril'),
(24, 450.00, '2024-04-15', 'payé', 2, 'avril'),
(25, 0.00, NULL, 'impayé', 2, 'mai'),
(26, 450.00, '2024-05-01', 'payé', 2, 'mai'),
(27, 450.00, '2024-05-08', 'payé', 2, 'mai'),
(28, 450.00, '2024-05-12', 'payé', 2, 'mai'),
(29, 0.00, NULL, 'impayé', 2, 'mai'),
(30, 450.00, '2024-05-20', 'payé', 2, 'mai'),
-- Paiements du mois en cours (semestre 1 2024-2025)
(1, 450.00, '2024-10-05', 'payé', 3, 'octobre'),
(2, 450.00, '2024-10-03', 'payé', 3, 'octobre'),
(3, 450.00, '2024-10-10', 'payé', 3, 'octobre'),
(4, 450.00, '2024-10-07', 'payé', 3, 'octobre'),
(5, 450.00, '2024-10-02', 'payé', 3, 'octobre'),
(6, 0.00, NULL, 'impayé', 3, 'octobre'),
(7, 450.00, '2024-10-09', 'payé', 3, 'octobre'),
(8, 450.00, '2024-10-04', 'payé', 3, 'octobre'),
(9, 200.00, '2024-10-15', 'partiel', 3, 'octobre'),
(10, 450.00, '2024-10-08', 'payé', 3, 'octobre'),
(11, 0.00, NULL, 'impayé', 3, 'octobre'),
(12, 450.00, '2024-10-12', 'payé', 3, 'octobre'),
(13, 450.00, '2024-10-06', 'payé', 3, 'octobre'),
(14, 450.00, '2024-10-01', 'payé', 3, 'octobre'),
(15, 450.00, '2024-10-14', 'payé', 3, 'octobre'),
(16, 450.00, '2024-10-03', 'payé', 3, 'octobre'),
(17, 450.00, '2024-10-11', 'payé', 3, 'octobre'),
(18, 0.00, NULL, 'impayé', 3, 'octobre'),
(19, 450.00, '2024-10-09', 'payé', 3, 'octobre'),
(20, 450.00, '2024-10-05', 'payé', 3, 'octobre'),
(21, 450.00, '2024-10-10', 'payé', 3, 'octobre'),
(22, 450.00, '2024-10-08', 'payé', 3, 'octobre'),
(23, 450.00, '2024-10-07', 'payé', 3, 'octobre'),
(24, 0.00, NULL, 'impayé', 3, 'octobre'),
(25, 450.00, '2024-10-09', 'payé', 3, 'octobre'),
(26, 450.00, '2024-10-04', 'payé', 3, 'octobre'),
(27, 0.00, NULL, 'impayé', 3, 'octobre'),
(28, 450.00, '2024-10-12', 'payé', 3, 'octobre'),
(29, 450.00, '2024-10-06', 'payé', 3, 'octobre'),
(30, 450.00, '2024-10-03', 'payé', 3, 'octobre');

-- ============================================================================
-- Table : resultats_academiques
-- Résultats des élèves par session
-- ============================================================================
CREATE TABLE resultats_academiques (
    id SERIAL PRIMARY KEY,
    eleve_id INTEGER NOT NULL REFERENCES eleves(id),
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    moyenne GENERAL NUMERIC(4, 2),
    mention VARCHAR(20),
    validee BOOLEAN DEFAULT FALSE
);

INSERT INTO resultats_academiques (eleve_id, session_id, moyenne_generale, mention, validee) VALUES
-- Session 1 (Semestre 1 2023-2024)
(1, 1, 14.50, 'Assez bien', TRUE),
(2, 1, 12.30, NULL, TRUE),
(3, 1, 15.20, 'Bien', TRUE),
(4, 1, 11.80, NULL, TRUE),
(5, 1, 13.70, 'Assez bien', TRUE),
(6, 1, 10.50, NULL, TRUE),
(7, 1, 16.10, 'Très bien', TRUE),
(8, 1, 14.90, 'Assez bien', TRUE),
(9, 1, 13.20, NULL, TRUE),
(10, 1, 15.80, 'Bien', TRUE),
-- Session 2 (Semestre 2 2023-2024) - session précédente
(1, 2, 14.80, 'Assez bien', TRUE),
(2, 2, 13.10, NULL, TRUE),
(3, 2, 15.50, 'Bien', TRUE),
(4, 2, 12.90, NULL, TRUE),
(5, 2, 14.20, 'Assez bien', TRUE),
(6, 2, 11.30, NULL, TRUE),
(7, 2, 16.50, 'Très bien', TRUE),
(8, 2, 15.10, 'Bien', TRUE),
(9, 2, 13.80, NULL, TRUE),
(10, 2, 16.00, 'Très bien', TRUE),
(11, 2, 12.40, NULL, TRUE),
(12, 2, 14.60, 'Assez bien', TRUE),
(13, 2, 15.90, 'Bien', TRUE),
(14, 2, 13.50, NULL, TRUE),
(15, 2, 14.10, NULL, TRUE),
(16, 2, 15.30, 'Bien', TRUE),
(17, 2, 13.00, NULL, TRUE),
(18, 2, 12.80, NULL, TRUE),
(19, 2, 16.20, 'Très bien', TRUE),
(20, 2, 14.50, 'Assez bien', TRUE),
(21, 2, 11.90, NULL, TRUE),
(22, 2, 9.50, NULL, FALSE),
(23, 2, 13.60, NULL, TRUE),
(24, 2, 15.10, 'Bien', TRUE),
(25, 2, 10.20, NULL, FALSE),
(26, 2, 14.70, 'Assez bien', TRUE),
(27, 2, 12.10, NULL, TRUE),
(28, 2, 15.40, 'Bien', TRUE),
(29, 2, 11.50, NULL, TRUE),
(30, 2, 16.80, 'Très bien', TRUE),
-- Session 3 (Semestre 1 2024-2025) - session en cours
(1, 3, 15.00, 'Bien', TRUE),
(2, 3, 13.50, NULL, TRUE),
(3, 3, 16.00, 'Très bien', TRUE),
(4, 3, 14.20, 'Assez bien', TRUE),
(5, 3, 14.80, 'Assez bien', TRUE),
(6, 3, 11.00, NULL, TRUE),
(7, 3, 16.80, 'Très bien', TRUE),
(8, 3, 15.40, 'Bien', TRUE),
(9, 3, 14.10, NULL, TRUE),
(10, 3, 16.20, 'Très bien', TRUE);

-- ============================================================================
-- Index pour améliorer les performances
-- ============================================================================
CREATE INDEX idx_eleves_classe ON eleves(classe_id);
CREATE INDEX idx_paiements_eleve ON paiements(eleve_id);
CREATE INDEX idx_paiements_session ON paiements(session_id);
CREATE INDEX idx_paiements_statut ON paiements(statut);
CREATE INDEX idx_resultats_eleve ON resultats_academiques(eleve_id);
CREATE INDEX idx_resultats_session ON resultats_academiques(session_id);

-- ============================================================================
-- Vues utiles pour les démonstrations
-- ============================================================================

-- Vue : élèves avec leur classe
CREATE OR REPLACE VIEW v_eleves_classes AS
SELECT e.id, e.nom, e.prenom, e.date_naissance, e.statut, e.date_inscription,
       c.nom AS nom_classe, c.niveau, c.annee_scolaire
FROM eleves e
JOIN classes c ON e.classe_id = c.id;

-- Vue : statut de paiement par élève et session
CREATE OR REPLACE VIEW v_paiements_eleve_session AS
SELECT p.eleve_id, p.session_id,
       MAX(p.statut) AS dernier_statut,
       SUM(p.montant) AS total_paye,
       COUNT(*) AS nb_paiements
FROM paiements p
GROUP BY p.eleve_id, p.session_id;

-- ============================================================================
-- Fin du script
-- ============================================================================
SELECT 'Base scolaire fictive ecole_demo créée avec succès.' AS message;