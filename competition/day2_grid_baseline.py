import json
import time
import requests
import base64
from collections import defaultdict


def get_warehouse_coordinates(warehouse_id):
    """
    Récupère les coordonnées d'un entrepôt à partir de son ID
    """
    try:
        with open('las_brickas.json', 'r') as f:
            las_brickas_data = json.load(f)

        warehouses_data = las_brickas_data['Warehouses']

        for warehouse in warehouses_data:
            if warehouse["Id"] == warehouse_id:
                return {"x": warehouse["Coordinates"]["X"], "y": warehouse["Coordinates"]["Y"]}

        raise ValueError(f"Entrepôt avec ID {warehouse_id} non trouvé")
    except Exception as e:
        print(f"Erreur lors de la récupération des coordonnées de l'entrepôt: {e}")
        return None


def get_customer_coordinates(customer_id):
    """
    Récupère les coordonnées d'un client à partir de son ID
    """
    try:
        with open('las_brickas.json', 'r') as f:
            las_brickas_data = json.load(f)

        customers_data = las_brickas_data['Customers']

        for customer in customers_data:
            if customer['Id'] == customer_id:
                return {"x": customer['Coordinates']['X'], "y": customer['Coordinates']['Y']}

        raise ValueError(f"Client avec ID {customer_id} non trouvé")
    except Exception as e:
        print(f"Erreur lors de la récupération des coordonnées du client: {e}")
        return None


def manhattan_distance(point1, point2):
    """
    Calcule la distance de Manhattan entre deux points
    """
    return abs(point1['x'] - point2['x']) + abs(point1['y'] - point2['y'])


def load_day_data(day_number):
    """
    Charge les données du jour depuis le fichier JSON
    """
    try:
        with open(f'day_{day_number}.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Erreur lors du chargement du fichier day_{day_number}.json: {e}")
        return None


def submit_solution(solution):
    """
    Soumet une solution à l'API avec l'URL correcte
    """
    # L'URL correcte est sans le /api
    base_url = "https://opti.csgames.org"

    # Préparation de l'authentification
    credentials = solution['credentials']
    auth_str = f"{credentials['teamName']}:{credentials['password']}"
    auth_header = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Basic {auth_header}",
        "accept": "text/plain"
    }

    print(f"Soumission de la solution pour le jour {solution['dayNumber']}...")
    try:
        # Afficher les informations d'authentification pour vérification
        print(f"Utilisation des identifiants: {credentials['teamName']} / {credentials['password']}")

        # L'endpoint correct est /Solution (sans /api)
        response = requests.post(f"{base_url}/Solution", headers=headers, json=solution)

        if response.status_code == 200:
            result = response.json()
            print(f"Solution soumise avec succès!")
            print(f"Score: {result.get('score', 'N/A')}")
            print(f"Min Score: {result.get('minScore', 'N/A')}")
            print(f"Timestamp: {result.get('timestamp', 'N/A')}")
            return result
        else:
            print(f"Erreur lors de la soumission: Code {response.status_code}")
            print(f"Réponse: {response.text}")

            # Afficher plus de détails pour déboguer
            print(f"URL utilisée: {base_url}/Solution")
            print(f"En-têtes: {headers}")
            print(f"Premier élément de la solution: {solution['steps'][0]}")

            # Essayons d'afficher une partie du JSON pour vérifier
            print("Aperçu des données envoyées:")
            print(f"dayNumber: {solution['dayNumber']}")
            print(f"Nombre d'étapes: {len(solution['steps'])}")

            return None
    except Exception as e:
        print(f"Exception lors de la soumission: {e}")
        return None


def fast_solve_day2():
    """
    Solution rapide et simple pour le jour 2
    Utilise une approche de clustering par grille et une heuristique simple
    """
    print("Chargement des données du jour 2...")
    start_time = time.time()

    # Chargement des données
    data = load_day_data(2)
    if not data:
        print("Impossible de charger les données du jour 2")
        return

    # Extraction des éléments clés
    truck = data['Trucks'][0]
    warehouse = data['Warehouses'][0]
    customers = data['Customers']

    # Obtention des coordonnées
    warehouse_coords = get_warehouse_coordinates(warehouse['Id'])
    customer_coords = {}
    for customer in customers:
        coords = get_customer_coordinates(customer['Id'])
        if coords:
            customer_coords[customer['Id']] = coords

    print(f"Données préparées en {time.time() - start_time:.2f} secondes")
    print(f"Traitement de {len(customers)} clients...")

    # Stratégie: Utiliser une grille pour regrouper les clients par proximité géographique
    # et les traiter par groupes

    # 1. Division de la carte en grille 10x10
    grid_size = 10
    cell_width = 5000 // grid_size
    cell_height = 5000 // grid_size

    # 2. Placer chaque client dans sa cellule de grille
    grid = defaultdict(list)
    for cid, coords in customer_coords.items():
        grid_x = coords['x'] // cell_width
        grid_y = coords['y'] // cell_height
        grid[(grid_x, grid_y)].append(cid)

    # 3. Déterminer la cellule de l'entrepôt
    warehouse_grid_x = warehouse_coords['x'] // cell_width
    warehouse_grid_y = warehouse_coords['y'] // cell_height
    warehouse_cell = (warehouse_grid_x, warehouse_grid_y)

    # 4. Calculer les distances de Manhattan des cellules à la cellule de l'entrepôt
    grid_distances = {}
    for cell in grid.keys():
        grid_distances[cell] = abs(cell[0] - warehouse_cell[0]) + abs(cell[1] - warehouse_cell[1])

    # 5. Trier les cellules par distance à l'entrepôt
    sorted_cells = sorted(grid.keys(), key=lambda cell: grid_distances[cell])

    # 6. Créer un itinéraire qui parcourt les cellules dans l'ordre de proximité à l'entrepôt
    route = []
    for cell in sorted_cells:
        # Pour chaque cellule, trier les clients par distance à l'entrepôt
        clients_in_cell = grid[cell]
        clients_in_cell.sort(key=lambda cid: manhattan_distance(warehouse_coords, customer_coords[cid]))
        route.extend(clients_in_cell)

    print(f"Itinéraire calculé en {time.time() - start_time:.2f} secondes")

    # 7. Collecte de toutes les commandes
    all_orders = []
    for customer in customers:
        for order in customer['Orders']:
            all_orders.append({
                'customerId': customer['Id'],
                'legoId': order['LegoId'],
                'quantity': order['Quantity']
            })

    # 8. Génération des étapes
    steps = []

    # Chargement de tous les Legos (capacité illimitée au jour 2)
    for order in all_orders:
        steps.append(f"load truck={truck['Id']} quantity={order['quantity']} lego={order['legoId']}")

    # Dictionnaire pour accélérer la recherche des commandes par client
    customer_orders_dict = defaultdict(list)
    for order in all_orders:
        customer_orders_dict[order['customerId']].append(order)

    # Visite des clients selon l'itinéraire
    for customer_id in route:
        steps.append(f"move_to_customer truck={truck['Id']} customer={customer_id}")

        # Livraison de tous les Legos pour ce client
        customer_orders = customer_orders_dict[customer_id]
        for order in customer_orders:
            steps.append(f"deliver truck={truck['Id']} quantity={order['quantity']} lego={order['legoId']}")

    # Retour à l'entrepôt
    steps.append(f"move_to_warehouse truck={truck['Id']} warehouse={warehouse['Id']}")

    print(f"Solution générée en {time.time() - start_time:.2f} secondes")
    print(f"Total de {len(steps)} étapes")

    # Création de la solution
    solution = {
        "credentials": {
            "teamName": "uOttaCommit",
            "password": "<REDACTED>"
        },
        "dayNumber": 2,
        "steps": steps
    }

    # Enregistrement de la solution dans un fichier
    try:
        with open('solution_day2_final.json', 'w') as f:
            json.dump(solution, f, indent=2)
        print("Solution enregistrée dans solution_day2_final.json")
    except Exception as e:
        print(f"Erreur lors de l'enregistrement de la solution: {e}")

    # Afficher quelques étapes pour vérification
    print("\nExemples d'étapes:")
    for i in range(min(5, len(steps))):
        print(f"  - {steps[i]}")

    print("\nTemps total: {:.2f} secondes".format(time.time() - start_time))

    # Soumettre la solution
    # [repo note] Submission disabled by default: the competition API is offline.
    import os
    if os.environ.get("CSGAMES_SUBMIT") == "1":
        submit_result = submit_solution(solution)

    return solution


if __name__ == "__main__":
    print("Démarrage de la résolution rapide du jour 2...")
    solution = fast_solve_day2()
    print("Terminé!")