import csv
import random
from datetime import datetime, timedelta

# Configurações
NUM_EPICS = 150
NUM_ISSUES = 500
PROJECTS = ['PROJ-A', 'PROJ-B', 'PROJ-C', 'PROJ-D']
TEAMS = ['Team Alpha', 'Team Beta', 'Team Gamma', 'Team Delta', 'Team Epsilon']
PRIORITIES = ['P0', 'P1', 'P2', 'P3', 'P4']

def random_date(start_date, end_date):
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    return start_date + timedelta(days=random_days)

def generate_epic_dates(start_date):
    dates = {'New Idea': start_date.strftime('%Y-%m-%d')}
    current = start_date
    
    # Define o status do epic (30% não iniciado, 40% em progresso, 30% completo)
    status = random.choices(['not_started', 'in_progress', 'completed'], weights=[0.3, 0.4, 0.3])[0]
    
    if status == 'not_started':
        return dates, 'not_started'
    
    # Planning (pode pular)
    if random.random() > 0.2:
        current += timedelta(days=random.randint(1, 5))
        dates['Planning'] = current.strftime('%Y-%m-%d')
    
    # In Execution
    current += timedelta(days=random.randint(1, 7))
    dates['In Execution'] = current.strftime('%Y-%m-%d')
    
    if status == 'in_progress':
        # Pode estar em Under Review ou não
        if random.random() > 0.5:
            current += timedelta(days=random.randint(7, 20))
            dates['Under Review'] = current.strftime('%Y-%m-%d')
        return dates, 'in_progress'
    
    # Under Review (pode pular)
    if random.random() > 0.3:
        current += timedelta(days=random.randint(5, 15))
        dates['Under Review'] = current.strftime('%Y-%m-%d')
    
    # Pending Release
    current += timedelta(days=random.randint(3, 10))
    dates['Pending Release'] = current.strftime('%Y-%m-%d')
    
    # Released
    current += timedelta(days=random.randint(1, 5))
    dates['Released'] = current.strftime('%Y-%m-%d')
    
    return dates, 'completed'

def generate_issue_dates(start_date, parent_status):
    dates = {'Backlog': start_date.strftime('%Y-%m-%d')}
    current = start_date
    
    # Se o parent não está completo, alguns filhos podem estar completos
    # Se o parent está completo, todos os filhos devem estar completos
    if parent_status == 'not_started':
        status = random.choices(['not_started', 'in_progress', 'completed'], weights=[0.5, 0.4, 0.1])[0]
    elif parent_status == 'in_progress':
        status = random.choices(['not_started', 'in_progress', 'completed'], weights=[0.2, 0.5, 0.3])[0]
    else:  # completed
        status = 'completed'
    
    if status == 'not_started':
        return dates, 'not_started'
    
    # Ready to Development (pode pular)
    if random.random() > 0.3:
        current += timedelta(days=random.randint(1, 3))
        dates['Ready to Development'] = current.strftime('%Y-%m-%d')
    
    # Dev In Progress
    current += timedelta(days=random.randint(1, 5))
    dates['Dev In Progress'] = current.strftime('%Y-%m-%d')
    
    if status == 'in_progress':
        # Pode estar em Code Review ou Code Completed
        progress = random.random()
        if progress > 0.6:
            current += timedelta(days=random.randint(1, 7))
            dates['In Code Review'] = current.strftime('%Y-%m-%d')
        if progress > 0.3:
            current += timedelta(days=random.randint(1, 3))
            dates['Code Completed'] = current.strftime('%Y-%m-%d')
        return dates, 'in_progress'
    
    # In Code Review (pode pular)
    if random.random() > 0.2:
        current += timedelta(days=random.randint(1, 3))
        dates['In Code Review'] = current.strftime('%Y-%m-%d')
    
    # Code Completed (pode pular)
    if random.random() > 0.3:
        current += timedelta(days=random.randint(1, 2))
        dates['Code Completed'] = current.strftime('%Y-%m-%d')
    
    # QA Validation (pode pular)
    if random.random() > 0.2:
        current += timedelta(days=random.randint(1, 4))
        dates['QA Validation'] = current.strftime('%Y-%m-%d')
    
    # Done
    current += timedelta(days=random.randint(1, 3))
    dates['Done'] = current.strftime('%Y-%m-%d')
    
    # Released
    current += timedelta(days=random.randint(1, 5))
    dates['Released'] = current.strftime('%Y-%m-%d')
    
    return dates, 'completed'

# Gerar Epics
epics = []
epic_statuses = {}
start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 10, 8)

for i in range(1, NUM_EPICS + 1):
    project = random.choice(PROJECTS)
    epic_id = f'{project}-{1000 + i}'
    team = random.choice(TEAMS)
    priority = random.choice(PRIORITIES)
    
    creation_date = random_date(start_date, end_date - timedelta(days=30))
    dates, status = generate_epic_dates(creation_date)
    epic_statuses[epic_id] = status
    
    # Resolution
    resolution = ''
    if status == 'completed':
        resolution = random.choices(['Resolved', 'Cancelled'], weights=[0.9, 0.1])[0]
    
    # Due Date
    due_date = ''
    if random.random() > 0.3:
        due_date = (creation_date + timedelta(days=random.randint(30, 120))).strftime('%Y-%m-%d')
    
    epic = {
        'ID': epic_id,
        'Link': '',
        'Name': '',
        'Issue Type': 'Epic',
        'Priority': priority,
        'Resolution': resolution,
        'Due Date': due_date,
        'Project': project,
        'Team': team,
        'Remaining Items': 0,  # Será calculado depois
        'New Idea': dates.get('New Idea', ''),
        'Planning': dates.get('Planning', ''),
        'In Execution': dates.get('In Execution', ''),
        'Under Review': dates.get('Under Review', ''),
        'Pending Release': dates.get('Pending Release', ''),
        'Released': dates.get('Released', '')
    }
    epics.append(epic)

# Gerar Issues
issues = []
epic_children = {epic['ID']: [] for epic in epics}

# Calcular quantos bugs vs tasks/stories (30% bugs)
num_bugs = int(NUM_ISSUES * 0.3)
num_with_parent = NUM_ISSUES - num_bugs

# Distribuir tasks/stories entre epics de forma desigual
epic_ids = [epic['ID'] for epic in epics]
issue_distribution = []
remaining = num_with_parent

for i, epic_id in enumerate(epic_ids):
    if i == len(epic_ids) - 1:
        count = remaining
    else:
        # Alguns epics têm muitos filhos, outros poucos
        if random.random() > 0.7:
            count = random.randint(1, 2)  # Epics pequenos
        elif random.random() > 0.5:
            count = random.randint(3, 5)  # Epics médios
        else:
            count = random.randint(6, 12)  # Epics grandes
        count = min(count, remaining)
    
    issue_distribution.extend([epic_id] * count)
    remaining -= count
    if remaining <= 0:
        break

random.shuffle(issue_distribution)

# Criar issues com parent
issue_counter = 1
for parent_id in issue_distribution:
    parent_epic = next(e for e in epics if e['ID'] == parent_id)
    project = parent_epic['Project']
    issue_id = f'{project}-{issue_counter}'
    issue_counter += 1
    
    issue_type = random.choice(['Task', 'Story'])
    team = parent_epic['Team']
    priority = random.choice(PRIORITIES)
    
    # Data de criação deve ser após ou igual à criação do epic
    epic_creation = datetime.strptime(parent_epic['New Idea'], '%Y-%m-%d')
    creation_date = random_date(epic_creation, end_date - timedelta(days=15))
    
    dates, status = generate_issue_dates(creation_date, epic_statuses[parent_id])
    
    resolution = ''
    if status == 'completed':
        resolution = random.choices(['Resolved', 'Cancelled'], weights=[0.95, 0.05])[0]
    
    due_date = ''
    if random.random() > 0.4:
        due_date = (creation_date + timedelta(days=random.randint(7, 45))).strftime('%Y-%m-%d')
    
    story_points = ''
    if issue_type == 'Story':
        story_points = str(random.choice([1, 2, 3, 5, 8, 13]))
    
    issue = {
        'ID': issue_id,
        'Link': '',
        'Name': '',
        'Issue Type': issue_type,
        'Priority': priority,
        'Resolution': resolution,
        'Due Date': due_date,
        'Story Points': story_points,
        'Parent': parent_id,
        'Project': project,
        'Team': team,
        'Backlog': dates.get('Backlog', ''),
        'Ready to Development': dates.get('Ready to Development', ''),
        'Dev In Progress': dates.get('Dev In Progress', ''),
        'In Code Review': dates.get('In Code Review', ''),
        'Code Completed': dates.get('Code Completed', ''),
        'QA Validation': dates.get('QA Validation', ''),
        'Done': dates.get('Done', ''),
        'Released': dates.get('Released', '')
    }
    issues.append(issue)
    epic_children[parent_id].append(issue)

# Criar bugs (sem parent)
for i in range(num_bugs):
    project = random.choice(PROJECTS)
    issue_id = f'{project}-{issue_counter}'
    issue_counter += 1
    
    team = random.choice(TEAMS)
    priority = random.choice(PRIORITIES)
    
    creation_date = random_date(start_date, end_date - timedelta(days=10))
    
    # Bugs têm ciclo mais rápido
    dates = {'Backlog': creation_date.strftime('%Y-%m-%d')}
    current = creation_date
    
    status = random.choices(['not_started', 'in_progress', 'completed'], weights=[0.2, 0.3, 0.5])[0]
    
    if status != 'not_started':
        current += timedelta(days=random.randint(1, 3))
        dates['Dev In Progress'] = current.strftime('%Y-%m-%d')
        
        if status == 'completed':
            if random.random() > 0.5:
                current += timedelta(days=random.randint(1, 2))
                dates['In Code Review'] = current.strftime('%Y-%m-%d')
            
            current += timedelta(days=random.randint(1, 2))
            dates['Done'] = current.strftime('%Y-%m-%d')
            
            current += timedelta(days=random.randint(1, 3))
            dates['Released'] = current.strftime('%Y-%m-%d')
    
    resolution = ''
    if status == 'completed':
        resolution = random.choices(['Resolved', 'Cancelled'], weights=[0.9, 0.1])[0]
    
    due_date = ''
    if priority in ['P0', 'P1'] and random.random() > 0.5:
        due_date = (creation_date + timedelta(days=random.randint(3, 14))).strftime('%Y-%m-%d')
    
    issue = {
        'ID': issue_id,
        'Link': '',
        'Name': '',
        'Issue Type': 'Bug',
        'Priority': priority,
        'Resolution': resolution,
        'Due Date': due_date,
        'Story Points': '',
        'Parent': '',
        'Project': project,
        'Team': team,
        'Backlog': dates.get('Backlog', ''),
        'Ready to Development': dates.get('Ready to Development', ''),
        'Dev In Progress': dates.get('Dev In Progress', ''),
        'In Code Review': dates.get('In Code Review', ''),
        'Code Completed': dates.get('Code Completed', ''),
        'QA Validation': dates.get('QA Validation', ''),
        'Done': dates.get('Done', ''),
        'Released': dates.get('Released', '')
    }
    issues.append(issue)

# Calcular Remaining Items para cada epic
for epic in epics:
    children = epic_children[epic['ID']]
    remaining = sum(1 for child in children if not child['Done'] and not child['Released'])
    epic['Remaining Items'] = remaining

# Escrever epics.csv
with open('epics.csv', 'w', newline='', encoding='utf-8') as f:
    fieldnames = ['ID', 'Link', 'Name', 'Issue Type', 'Priority', 'Resolution', 'Due Date', 
                  'Project', 'Team', 'Remaining Items', 'New Idea', 'Planning', 'In Execution', 
                  'Under Review', 'Pending Release', 'Released']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(epics)

# Escrever issues.csv
with open('issues.csv', 'w', newline='', encoding='utf-8') as f:
    fieldnames = ['ID', 'Link', 'Name', 'Issue Type', 'Priority', 'Resolution', 'Due Date', 
                  'Story Points', 'Parent', 'Project', 'Team', 'Backlog', 'Ready to Development', 
                  'Dev In Progress', 'In Code Review', 'Code Completed', 'QA Validation', 
                  'Done', 'Released']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(issues)

print(f"Gerados {len(epics)} epics e {len(issues)} issues")
print(f"- Bugs: {num_bugs}")
print(f"- Tasks/Stories com parent: {num_with_parent}")
print(f"\nArquivos criados: epics.csv e issues.csv")