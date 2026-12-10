# TransConnect

## Workshop Sécurité — Partie A

### Trois failles corrigées

1. Les ressources REST étaient accessibles sans authentification ni permissions par rôle.
2. Une expédition pouvait être publiée au nom d'une autre entreprise via le champ `entreprise`.
3. Les utilisateurs pouvaient modifier ou supprimer des objets appartenant à une autre entreprise.

Les champs propriétaires `entreprise` ou `transporteur` sont désormais déduits de l'utilisateur authentifié.

### Matrice 401 / 403 observée

| # | Compte | Requête | Attendu | Observé |
|---|---|---|---|---|
| 1 | Anonyme | `GET /api/expeditions/` | 401 | À tester |
| 2 | Token invalide | `GET ...` avec `Authorization: Token abc` | 401 | À tester |
| 3 | chargeur_a | `GET /api/expeditions/` | 200 | À tester |
| 4 | transporteur_a | `POST /api/expeditions/` | 403 | À tester |
| 5 | chargeur_a | `POST` valide | 201, entreprise A | À tester |
| 6 | chargeur_a | `PATCH` expédition de chargeur_b | 403 | À tester |
| 7 | chargeur_a | `PATCH` sa propre expédition | 200 | À tester |
| 8 | chargeur_a | `DELETE` sa propre expédition | 204 | À tester |
| 9 | admin_a | `DELETE` expédition de chargeur_b | 204 | À tester |
| 10 | transporteur_a | `DELETE` une expédition | 403 | À tester |

### Questions — Partie A

1. Le cas anonyme renvoie 401 parce qu'aucune authentification n'est fournie. Un utilisateur authentifié mais non autorisé reçoit 403, car son identité est connue mais sa permission est refusée.
2. Avec `SessionAuthentication` en premier, une requête anonyme peut être contrôlée par une session CSRF et observer une réponse différente (`403` sur certains accès protégés) au lieu d'être uniquement reconnue comme non authentifiée. L'ordre d'origine doit être restauré.
3. Oui, cela peut être trop permissif : l'expéditeur ne devrait pas pouvoir modifier lui-même les statuts opérationnels comme `livree`. Il faudrait restreindre les transitions de statut à l'entreprise transporteur ou à un flux métier réservé aux administrateurs, ou exposer des actions dédiées.

## Sécurité

### Matrice finale des droits

| Ressource | Liste / lecture | Création | Modification / suppression |
|---|---|---|---|
| Expedition | Anonyme non autorisé; chargeur sur ses expéditions; transporteur sur les expéditions publiées; admin tout | Chargeur uniquement | Propriétaire entreprise ou admin |
| Vehicule | Utilisateur authentifié; transporteur limité à son entreprise; admin tout | Transporteur uniquement | Propriétaire entreprise ou admin |
| Offre | Transporteur sur ses offres; chargeur sur les offres de ses expéditions; admin tout | Transporteur uniquement | Propriétaire entreprise ou admin |
| Offre de concurrence | Liste des offres d'une expédition réservée au chargeur propriétaire ou à l'admin | Transporteur uniquement | Propriétaire entreprise ou admin |

Un transporteur ne doit pas consulter les offres de ses concurrents, car cela révélerait leurs prix, délais et stratégie commerciale avant la sélection.

### Token DRF / JWT

| Critère | Token DRF | JWT (SimpleJWT) |
|---|---|---|
| Où est-il vérifié ? | Valeur comparée à une entrée `Token` en base | Signature vérifiée localement puis revendications vérifiées |
| Durée de vie | Pas d'expiration par défaut | Access 15 minutes, refresh 1 jour |
| Comment le révoquer ? | Suppression de l'enregistrement en base | Blacklist ou rafraîchisseur désactivé; révocation avancée requise |
| Idéal pour… | Petits services ou intégrations simples | Applications mobiles, ERP et systèmes distribués |

Un JWT n'est pas chiffré : son payload est encodé et peut être lu par toute personne possédant le jeton. Il ne faut jamais y placer de secret, mot de passe ou donnée sensible.

### Authentification disponible

- Token DRF : `POST /api/auth/token/`
- JWT : `POST /api/auth/jwt/`
- Renouvellement JWT : `POST /api/auth/jwt/refresh/`
- JWT : `Authorization: Bearer <access>`
- Token DRF : `Authorization: Token <token>`
