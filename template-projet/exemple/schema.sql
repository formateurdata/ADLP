-- Tables fictives, base Oracle 19c. Les données sont celles des deux fichiers CSV.

CREATE TABLE droits (
  contrat         VARCHAR2(10) PRIMARY KEY,
  produit         VARCHAR2(60) NOT NULL,
  metrique        VARCHAR2(40) NOT NULL,
  quantite        NUMBER       NOT NULL,
  fin_de_support  DATE
);

CREATE TABLE installations (
  serveur         VARCHAR2(40) NOT NULL,
  environnement   VARCHAR2(20) NOT NULL,
  produit         VARCHAR2(60) NOT NULL,
  version         VARCHAR2(10),
  coeurs          NUMBER,
  utilisateurs    NUMBER,
  date_collecte   DATE         NOT NULL
);
