from flask import Flask, Blueprint, request, jsonify, session, redirect, make_response, url_for, render_template
from flask_cors import CORS
from sqlalchemy import create_engine, text
from flasgger import Swagger, swag_from, LazyJSONEncoder
from functools import wraps
import argparse
import secrets
import json
import os
import hashlib
from datetime import datetime, date


#area for hash
def hash_password(password, salt=None):
    if not salt:
        salt = os.urandom(16)  # Gera um salt aleatório de 16 bytes
    hashed = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt, hashed

def verify_password(stored_password, providded_password, salt):
    hashed = hashlib.pbkdf2_hmac('sha256', providded_password.encode('utf-8'), bytes.fromhex(salt), 100000)
    return stored_password == hashed.hex()

# docs for flask https://flask.palletsprojects.com/en/3.0.x/tutorial/layout/


#(datetime.now()).strftime("%Y-%m-%d %H:%M:%S") for DATETIME
#date.today() for DATE 

CONFIG_PATH = ''
#creating app
app = Flask(__name__)
CORS(app)


Swagger(app, template_file='../swagger/definitions.yaml')


#configuring SQLAlchemy database, reminders it's relative to the app instance folder
# https://www.digitalocean.com/community/tutorials/how-to-use-flask-sqlalchemy-to-interact-with-databases-in-a-flask-application is a good guide 
# https://repo.dsi.tecnico.ulisboa.pt/network-ports/application/backend for inspiration on how to structure the app
#this exists for testitng purposes carting a global connection to the database
engine = create_engine("mysql://diogo:Diogo12398@localhost/Keypass")


#implementation for later use requires replacement of engine.connect() with get_db_engine().connect()
#def db_string():
#    with open(CONFIG_PATH, 'r') as f:
#        config = json.load(f)
#        return f"mysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['db_name']}?ssl_ca={config['ca_path']}"

#def get_db_engine():
#   return create_engine(db_string())



# ===================================== BASIC ======================================= #

# ===================================== GERAL ======================================= #

@app.route('/geral', methods=['GET'])
def get_geral():
    query = text("""
        SELECT
            'individual' AS access_type,
            a.access_id AS access_id,
            a.ist_number AS ist_number,
            p.ppl_name AS name,
            a.room_id AS room_id,
            r.room_name AS room_name,
            a.revoked_at AS revoked_at,
            a.modified_at AS modified_at,
            a.observations AS observations,
            '' AS group_name
        FROM
            Access a
        JOIN
            People p ON a.ist_number = p.ist_number
        JOIN
            Rooms r ON a.room_id = r.room_id
        WHERE
            a.revoked_at IS NULL OR a.revoked_at > NOW()
            AND r.is_deleted = 0

        UNION ALL

        SELECT
            'group' AS access_type,
            gpa.grp_access_id AS access_id,
            m.ist_number AS ist_number,
            p.ppl_name AS name,
            gpa.room_id AS room_id,
            r.room_name AS room_name,
            gpa.revoked_at AS revoked_at,
            gpa.modified_at AS modified_at,
            gpa.observations AS observations,
            g.group_name AS group_name
        FROM
            Grp_ppl_access gpa
        JOIN
            Grp g ON gpa.group_id = g.group_id
        JOIN
            Rooms r ON gpa .room_id = r.room_id
        JOIN
            Members m ON g.group_id = m.group_id
        JOIN
            People p ON m.ist_number = p.ist_number
        WHERE
            (gpa.revoked_at IS NULL OR gpa.revoked_at > NOW())
            AND g.is_deleted_group = 0
            AND r.is_deleted = 0


    """)
    
    with engine.connect() as con:
        result = con.execute(query)
        geral = [{
            'access_type': row.access_type,
            'access_id': row.access_id,
            'ist_number': row.ist_number,
            'name': row.name,
            'room_id': row.room_id,
            'room_name': row.room_name,
            'revoked_at': row.revoked_at,
            'modified_at': row.modified_at,
            'observations': row.observations,
            'group_name': row.group_name
        } for row in result]
        
    return jsonify(geral), 200


# ===================================== PEOPLE ======================================= #
# gets all people from the database
@app.route('/people', methods=['GET'])
@swag_from('../swagger/get_people.yaml')
def get_people():
    with engine.connect() as con:
        
        query = text("SELECT * FROM People")
        people = con.execute(query)
        return jsonify([{'ist_number': person.ist_number, 'name': person.ppl_name, 'cellphone_number': person.cellphone_number, 'email': person.email} for person in people]), 200


    
#creates a person.
@app.route('/people', methods=['POST'])
@swag_from('../swagger/create_people.yaml')
def create_people():
    with engine.connect() as con:
        data = request.get_json()
        ist_number = data.get('ist_number', None)
        name = data.get('name', None)
        cellphone_number = data.get('cellphone_number', None)
        email = data.get('email', None)
        
        if ist_number is None:
            return jsonify({'message': 'Por favor adicione um Número IST'}) , 400
        if name is None:
            return jsonify({'message': 'Por favor adicione um Nome'}), 400
        if cellphone_number is None:
            return jsonify({'message': 'Por favor adicione um Número de Telemóvel'}), 400
        if email is None:
            return jsonify({'message': 'Por favor adicione um Email'}), 400
        
        check = text("SELECT * FROM People WHERE ist_number = :ist_number").bindparams(ist_number=ist_number)
        
        if  con.execute(check).fetchone() is not None:
            return jsonify({'message': 'Número IST já está sendo utilizado'}), 401
        
        insert = text("INSERT INTO People (ist_number, ppl_name, cellphone_number, email) VALUES ( :ist_number , :name  , :cellphone_number , :email );").bindparams(ist_number=ist_number, name=name, cellphone_number=cellphone_number, email=email)
        con.execute(insert)
        con.commit()
        return jsonify({'message': 'New person created!'}), 200


    
        
#functionality check:  tested passes
@app.route('/people', methods=['PUT'])
@swag_from('../swagger/update_person.yaml')
def update_person():
    with engine.connect() as con:
        data = request.get_json()
        ist_number = data.get('ist_number', None)
        #name, cellphone_number, email need fixing so that they will be none if an empty string
        name = data.get('name', None)
        cell_number = data.get('cellphone_number', None)
        email = data.get('email', None)
        if not ist_number:
            return jsonify({'message': 'Por favor adicione um Número IST'}) , 400
        
        if not name and not cell_number and not email:
            return jsonify({'message': 'Por favor adicione pelo menos um campo para mudar'}), 400
        
        query = text("SELECT * FROM People WHERE ist_number =  :ist_number ;").bindparams(ist_number=ist_number)
        if  con.execute(query).fetchone() is None:
            return jsonify({'message': 'Pessoa não encontrada'}), 404
        
        update = text("UPDATE People SET ppl_name = :name, cellphone_number = :cell_number, email = :email WHERE ist_number = :ist_number ;").bindparams(name=name, cell_number=cell_number, email=email, ist_number=ist_number)

        con.execute(update)
        con.commit()
        
    return jsonify({'message': 'Person updated!'}), 200


# ===================================== ROOMS ======================================= #

#functionality check: PASSES 
@app.route('/rooms', methods=['GET'])
@swag_from('../swagger/get_rooms.yaml')
def get_rooms():
    with engine.connect() as con:
        query = text("SELECT * FROM Rooms WHERE is_deleted = 0;")
        rooms = con.execute(query)
        
        return jsonify([{'room_id': room.room_id, 'room_name': room.room_name, 'floor': room.floor} for room in rooms]), 200
        
    
#functionality check: PASS 
@app.route('/rooms', methods=['POST'])
@swag_from('../swagger/create_room.yaml')
def create_room():
    with engine.connect() as con:
        data = request.get_json()
        room_name = data.get('room_name', None)
        floor = data.get('floor')
        
        if not room_name :
            return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
        if not floor :
            return jsonify({'message': 'Por favor adicione um Andar'}), 400
        
        query = text("SELECT * FROM Rooms WHERE room_name = :room_name;").bindparams(room_name=room_name)
        
        
        if  con.execute(query).fetchone() is None :
            insert = text("INSERT INTO Rooms(room_name, floor)  VALUES (:room_name, :floor )").bindparams(room_name=room_name, floor=floor)
            con.execute(insert)
            con.commit()
            return jsonify({'message': 'New room created!'}), 200
        
        if con.execute(query).fetchone().is_deleted == 1:
            update = text("UPDATE Rooms SET is_deleted = 0 WHERE room_name = :room_name;").bindparams(room_name=room_name)
            con.execute(update)
            con.commit()
            return jsonify({'message': 'Room revived!'}), 200
        
        return jsonify({'message': 'Sala já existe, opte por editá-la'}), 401


    
#functionality check: passes all tests
@app.route('/rooms', methods=['PUT'])
@swag_from('../swagger/update_room.yaml')
def update_room():
    with engine.connect() as con:
        data = request.get_json()
        room_name = data.get('room_name',  None)
        new_room_name = data.get('new_room_name', None)
        floor = data.get('floor')
        
        if room_name is None or not room_name:
            return jsonify({'message': 'Por favor insira o nome da sala que pretende atualizar'}), 400
        if not floor and not new_room_name:
            return jsonify({'message': 'Por favor preencha pelo menos um campo para continuar'}), 400
        
        query = text("SELECT * FROM Rooms WHERE room_name =  :room_name ;").bindparams(room_name=room_name)
        
        if con.execute(query).fetchone() is None:
            return jsonify({'message': 'Sala não encontrada'}), 404
       
        
        update = text("UPDATE Rooms SET floor = :floor, room_name = :new_room_name WHERE room_name = :room_name;").bindparams(floor=floor, new_room_name=new_room_name, room_name=room_name)
        if  not floor :
            update = text("UPDATE Rooms SET room_name = :new_room_name WHERE room_name = :room_name;").bindparams(new_room_name=new_room_name, room_name=room_name)
            con.execute(update)
            con.commit()
            return jsonify({'message': 'Room updated!'} ), 200

            
        try:
            floor = int(floor)
        except ValueError:
            return jsonify({'message': 'Andar tem de ser um número'}), 400
        
        if not new_room_name :
            update = text("UPDATE Rooms SET floor = :floor WHERE room_name = :room_name;").bindparams(floor=floor, room_name=room_name)
        con.execute(update)
        con.commit()
        
        return jsonify({'message': 'Room updated!'} ), 200


#functionality check: pass
#make a check to delete all accesses to the room
@app.route('/rooms', methods=['DELETE'])
@swag_from('../swagger/room_delete.yaml')
def delete_room():
    with engine.connect() as con:
        
        room_name = request.args.get('room_name')
        
        if not room_name :
            return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
        
        
        update = text("UPDATE Rooms SET is_deleted = 1 WHERE room_name = :room_name;").bindparams(room_name=room_name)
        con.execute(update)
        con.commit()
        return jsonify({'message': 'Room deleted!'}), 200
#end rooms routes

# ===================================== ACCESSES ======================================= #

#functionality check: checked passes tests
@app.route('/access', methods=['GET'])
@swag_from('../swagger/get_access.yaml')
def get_all_accesses():
    with engine.connect() as con:   
        query = text("SELECT  acss.ist_number, rm.room_name, rm.floor , ppl.ppl_name,  acss.created_at, acss.modified_at, acss.observations\
                FROM Access AS acss INNER JOIN Rooms AS rm ON acss.room_id = rm.room_id \
                INNER JOIN  People AS ppl ON acss.ist_number = ppl.ist_number \
                WHERE (acss.revoked_at > NOW() OR acss.revoked_at IS NULL) AND rm.is_deleted = 0;")
        access = con.execute(query)
        return jsonify([{'ist_number': access.ist_number,  'ppl_name': access.ppl_name, 'room_name': access.room_name, 'floor': access.floor, 'created_at': access.created_at, 'modified_at': access.modified_at, 'observations': access.observations} for access in access]), 200
    
    
#functionality check: checked passes tests
@app.route('/access', methods=['POST'])
@swag_from('../swagger/create_access.yaml')
def create_access():
    with engine.connect() as con:
        data = request.get_json()
        
        ist_id = data.get('ist_number', None)
        room_name = data.get('room_name', None)
        room_floor = data.get('floor', None)
        observations = data.get('observations', None)
        date = data.get('date', None)
        
        room_query = text("SELECT room_id  FROM Rooms WHERE room_name = :room_name AND floor = :room_floor AND is_deleted = 0 ;").bindparams(room_name=room_name, room_floor=room_floor)
        ist_id_query = text("SELECT * FROM People WHERE ist_number = :ist_number;").bindparams(ist_number=ist_id)
        
        print(data)
        if not ist_id :
            print("1")
            return jsonify({'message': 'Por favor adicione um Número IST'}), 400
        if not room_name :
            print("2")
            return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
        if not room_floor :
            print("3")
            return jsonify({'message': 'Por favor adicione um Andar'}), 400
        
        if datetime.fromisoformat(date) <= datetime.today():
            print("4")
            return jsonify({'message': 'Data está no passado, mude para o futuro'}), 400
        
        if not datetime.fromisoformat(date):
            print("5")
            return jsonify({'message': 'Por favor coloque uma data'}), 400
        
        elif not date :
            date = "NULL"
            
        if not observations :
            observations = "NULL"
        
        if con.execute(ist_id_query).fetchone() is None:
            return jsonify({'message': 'Pessoa não encontrada'}), 404
        
        if con.execute(room_query).fetchone() is None :
            return jsonify({'message': 'Sala não encontrada'}), 404
        
        
        room_id = con.execute(room_query).fetchone().room_id
        
        query = text("SELECT * FROM Access WHERE ist_number = :ist_number AND room_id = :room_id ;").bindparams(ist_number=ist_id, room_id=room_id)
        
        # changes to time can be frontend for calculations etc (should simplify the process)
        # should verify if the access is exactly the same as the one that is being inputed
        # might not need to be checked 
        if con.execute(query).fetchone() is not None :
            return jsonify({'message': 'Acesso já concedido, opte por editar'}), 401
        
        query = text("INSERT INTO Access (created_at, ist_number, room_id, revoked_at, observations) VALUES (NOW() , :ist_number, :room_id, :date , :observations);").bindparams(ist_number=ist_id, room_id=room_id, date=date ,observations=observations)
        con.execute(query)
        con.commit()
        return jsonify({'message': 'New access created!'}), 200
    


#functionality check: checked passes tests
#add modified_at 
@app.route('/access', methods=['DELETE'])
@swag_from('../swagger/revoke_access.yaml')
def revoke_access():
    with engine.connect() as con:
       
        ist_number = request.args.get('ist_number' , None)
        room_name = request.args.get('room_name', None)
        
        if not ist_number or not room_name:
            return jsonify({'message': 'Por favor adicione um Número IST e o Nome da Sala'}), 400
        
        room_query = text("SELECT * FROM Rooms WHERE room_name = :room_name ;").bindparams(room_name=room_name)

        if not con.execute(room_query).fetchone():
            return jsonify({'message': 'Sala não encontrada'}), 404
        
        room_id = con.execute(room_query).fetchone().room_id
        
        
        
        delete = text("SELECT * FROM Access WHERE ist_number = :ist_number AND room_id = :room_id AND (revoked_at > NOW() OR revoked_at IS NULL );").bindparams(ist_number=ist_number, room_id=room_id)
        
        if  con.execute(delete).fetchone() is None:
            return jsonify({'message': 'Acesso não encontrado ou já revogado'}), 404
        
        query = text("UPDATE Access SET revoked_at = CURRENT_DATE(), modified_at = NOW() WHERE ist_number = :ist_number AND room_id = :room_id;").bindparams(ist_number=ist_number, room_id=room_id)
        con.execute(query)
        con.commit()
        
        return jsonify({'message': 'Access revoked!'}), 200
        

#functionality check: PASSES TESTS
@app.route('/access', methods=['PUT'])
@swag_from('../swagger/update_access.yaml')
def update_access():
    with engine.connect() as con:
        data = request.get_json()
        
        
        ist_number = data.get('ist_number', None)
        room_name = data.get('room_name', None)
        date = data.get('date', None)
        room_floor = data.get('floor', None)
        observations = data.get('observations', None)
        
        room_check = text("SELECT room_id FROM Rooms WHERE room_name = :room_name;").bindparams(room_name=room_name)
        room_check_floor = text("SELECT room_id FROM Rooms WHERE room_name = :room_name AND floor  = :room_floor;").bindparams(room_name=room_name, room_floor=room_floor)
        



        if date and datetime.fromisoformat(date) <= datetime.today():
            return jsonify({'message': 'Data está no passado, por favor insira uma data no futuro'}), 400
        
        
        if not con.execute(room_check).fetchone(): 
            return jsonify({'message': 'Sala não encontrada'}), 404
        elif not con.execute(room_check_floor).fetchone():
            return jsonify({'message': 'Combinação de Nome e Andar inválida'}), 400
        
        room_id = con.execute(room_check).fetchone().room_id
        check = text("SELECT * FROM Access WHERE ist_number = :ist_number AND room_id = :room_id AND (revoked_at > NOW() OR revoked_at IS NULL);").bindparams(ist_number=ist_number, room_id=room_id)
        
        if not con.execute(check).fetchone():
            return jsonify({'message': 'Acesso não encontrado'}), 404

        if not date and observations:
            update = text("UPDATE Access SET observations = :observations, modified_at = NOW() WHERE ist_number = :ist_number AND room_id = :room_id;").bindparams(observations=observations, ist_number=ist_number, room_id=room_id)
           
        elif date and not observations:
            update = text("UPDATE Access SET revoked_at = :date, modified_at = NOW() WHERE ist_number = :ist_number AND room_id = :room_id;").bindparams(date=date, ist_number=ist_number, room_id=room_id)
            
        elif date and observations:
            update = text("UPDATE Access SET revoked_at = :date, observations = :observations, modified_at = NOW() WHERE ist_number = :ist_number AND room_id = :room_id;").bindparams(date=date, observations=observations, ist_number=ist_number, room_id=room_id)
            
        
        con.execute(update)
        con.commit()
        return jsonify({'message': ' updated!'} ), 200
    


# ===================================== BETA ======================================= #


# ===================================== GROUPS ======================================= #
#functionality check: pass
@app.route('/group', methods=['GET'])
@swag_from('../swagger/get_group.yaml')
def get_groups():
   with engine.connect() as con:
       query = "SELECT * FROM Grp WHERE is_deleted_group = 0;"
       grp = con.execute(text(query))
       return jsonify([{'group_id': grp.group_id, 'group_name': grp.group_name, 'is_deleted_group': grp.is_deleted_group} for grp in grp])


#functionality check: pass
@app.route('/group', methods=['POST'])
@swag_from('../swagger/create_groups.yaml')
def create_grp():
    with engine.connect() as con:
        data = request.get_json()
        group_name = data['group_name']

        with engine.connect() as con:
            data = request.get_json()
            
            if not group_name:
                return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
            
            query = text("SELECT * FROM Grp WHERE group_name = :group_name;").bindparams(group_name=group_name)
            
            
            if  con.execute(query).fetchone() is None :
                insert = text("INSERT INTO Grp(group_name)  VALUES (:group_name)").bindparams(group_name=group_name)
                con.execute(insert)
                con.commit()
                return jsonify({'message': 'New group name created!'}), 200
            
            if con.execute(query).fetchone().is_deleted_group == 1:
                update = text("UPDATE Grp SET is_deleted_group = 0 WHERE group_name = :group_name;").bindparams(group_name=group_name)
                con.execute(update)
                con.commit()
                return jsonify({'message': 'Group revived!'}), 200
            
            return jsonify({'message': 'Grupo já existe e está ativo'}), 401
    
#functionality check: pass        
@app.route('/group', methods=['DELETE'])
@swag_from('../swagger/delete_group.yaml')
def delete_group():
    with engine.connect() as con:
        
        group_name = request.args.get('group_name')
        
        if not group_name :
            return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
        
        
        update = text("UPDATE Grp SET is_deleted_group = 1 WHERE group_name = :group_name;").bindparams(group_name=group_name)
        con.execute(update)
        con.commit()
        return jsonify({'message': 'Group deleted!'}), 200
    

# ===================================== Members ======================================= #
#functionaly: passes
@app.route('/member', methods=['GET'])
@swag_from('../swagger/get_member.yaml')
def get_member():
    with engine.connect() as con:
       query = """
            SELECT Members.ist_number, Grp.group_name, People.ppl_name
            FROM Members
            JOIN Grp ON Members.group_id = Grp.group_id 
            JOIN People ON Members.ist_number = People.ist_number
            WHERE Members.is_removed_member IS NULL
            AND Grp.is_deleted_group = 0
            """
       result = con.execute(text(query)).fetchall()
       return jsonify([{'ist_number': row[0], 'group_name': row[1], 'name': row[2]} for row in result])
    
#functionaly: passes
@app.route('/member', methods=['POST'])
@swag_from('../swagger/create_member.yaml')
def create_member():
    data = request.get_json()
    
    ist_number = data.get('ist_number')
    group_name = data.get('group_name')
    
    with engine.connect() as con:
        
        group_query = text("SELECT group_id FROM Grp WHERE group_name = :group_name")
        group_result = con.execute(group_query, {'group_name': group_name}).fetchone()
        ist_check = text("SELECT * FROM People WHERE ist_number = :ist_number").bindparams(ist_number=ist_number)
        ist_check_result = con.execute(ist_check).fetchone()

        if not ist_check_result:
            return jsonify({'message': 'Número IST não encontrado'}), 404
        
        if not group_result:
            return jsonify({'message': 'Grupo não enconrtrado'}), 404
        

        
        group_id = group_result[0]  
        
        check_query = text("SELECT * FROM Members WHERE ist_number = :ist_number AND group_id = :group_id")
        result = con.execute(check_query, {'ist_number': ist_number, 'group_id': group_id}).fetchone()
        
        if result:
            if result[3] is not None:
                
                update_query = text("UPDATE Members SET is_removed_member = NULL WHERE ist_number = :ist_number AND group_id = :group_id")
                con.execute(update_query, {'ist_number': ist_number, 'group_id': group_id})
                con.commit()
                return jsonify({'message': 'Member revived!'}), 200
            return jsonify({'message': 'Pessoa já está no grupo'}), 401
        
        insert_query = text("INSERT INTO Members (ist_number, group_id) VALUES (:ist_number, :group_id)")
        con.execute(insert_query, {'ist_number': ist_number, 'group_id': group_id})
        con.commit()
        
        return jsonify({'message': 'Novo membro adicionado!'}), 200

#functionaly: passes
@app.route('/member', methods=['DELETE'])
@swag_from('../swagger/remove_member.yaml')
def remove_member():
    with engine.connect() as con:
        ist_number = request.args.get('ist_number')
        group_name = request.args.get('group_name')
        
        if not group_name and not ist_number:
            return jsonify({'message': 'Por favor adicione credenciais'}), 400
        
        query = text("""
            UPDATE Members
            SET Members.is_removed_member = CURRENT_DATE 
            WHERE Members.ist_number = :ist_number 
            AND Members.is_removed_member IS NULL
            AND Members.group_id IN (SELECT Grp.group_id FROM Grp WHERE Grp.group_name = :group_name)
        """)
        con.execute(query, {'ist_number': ist_number, 'group_name': group_name})
        con.commit()
        return jsonify({'message': 'Member removed!'}), 200
    
# ===================================== ACCESS GROUP ======================================= #

@app.route('/group_access', methods=['GET'])
@swag_from('../swagger/get_grp_access.yaml')
def get_grp_access():
   with engine.connect() as con:
            query = """
            SELECT Grp.group_name, Rooms.room_name, Rooms.floor, Grp_ppl_access.observations, Grp_ppl_access.create_at, Grp_ppl_access.modified_at
            FROM Grp
            JOIN Grp_ppl_access ON Grp.group_id = Grp_ppl_access.group_id
            JOIN Rooms ON Grp_ppl_access.room_id = Rooms.room_id
            WHERE (Grp_ppl_access.revoked_at > NOW() OR Grp_ppl_access.revoked_at IS NULL) AND Grp.is_deleted_group = 0 AND Rooms.is_deleted = 0
            """
            result = con.execute(text(query)).fetchall()

            access_list = []
            for row in result:
                access_item = {
                    'group_name': row[0],
                    'room_name': row[1],
                    'floor': row[2],
                    'observations': row[3],
                    'created_at': row[4].isoformat() if row[4] else None,  # Convert datetime to ISO format string if not None
                    'modified_at': row[5].isoformat() if row[5] else None   # Convert datetime to ISO format string if not None
                }
                access_list.append(access_item)

            return jsonify(access_list), 200


@app.route('/group_access', methods=['POST'])
@swag_from('../swagger/create_grp_access.yaml')
def create_grp_access():
    with engine.connect() as con:   
      data = request.get_json()

    group_name = data.get('group_name')
    room_name = data.get('room_name')
    room_floor = data.get('floor')
    observations = data.get('observations')
    date = data.get('date')
 
    if not group_name:
        return jsonify({'message': 'Por favor adicione um Nome de Grupo'}), 400
    if not room_name:
        return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
    if not room_floor:
        return jsonify({'message': 'Por favor adicione um Andar'}), 400
    
    
    if datetime.fromisoformat(date) <= datetime.today():
            return jsonify({'message': 'Data precisa de estar no futuro'}), 400
    else:
        date = None
    
    
    with engine.connect() as con:
        # group_id
        group_query = text("SELECT group_id FROM Grp WHERE (Grp.is_deleted_group = 0) AND group_name = :group_name;")
        group_id = con.execute(group_query, {'group_name': group_name}).scalar()
        
        if not group_id:
            return jsonify({'message': 'Grupo não encontrado'}), 404
        
        # room_id
        room_query = text("SELECT room_id FROM Rooms r WHERE (r.is_deleted = 0) AND r.room_name = :room_name AND r.floor = :room_floor;")
        room_id = con.execute(room_query, {'room_name': room_name, 'room_floor': room_floor}).scalar()
        
        if not room_id:
            return jsonify({'message': 'Sala não encontrada'}), 404
        
        query = text("SELECT * FROM Grp_ppl_access WHERE room_id = :room_id AND group_id = :group_id;").bindparams(room_id=room_id, group_id=group_id)

        if con.execute(query).fetchone() is not None:
            return jsonify({'message': 'Grupo já existe, opte por editar '}), 401
     
        insert_query = text("""
            INSERT INTO Grp_ppl_access (grp_access_id, room_id, group_id, observations, create_at, revoked_at, modified_at)
            VALUES (NULL, :room_id, :group_id, :observations, NOW(), :date, NULL);
        """)
        
        con.execute(insert_query, {'room_id': room_id, 'group_id': group_id, 'observations': observations, 'date': date})
        con.commit()
    
    return jsonify({'message': 'New access created!'}), 200



@app.route('/group_access', methods=['DELETE'])
@swag_from('../swagger/revoke_grp_access.yaml')
def revoke_grp_access():
    with engine.connect() as con:
       
        group_name = request.args.get('group_name' , None)
        room_name = request.args.get('room_name', None)
        
        if not group_name:
            return jsonify({'message': 'Por favor adicione um Nome de Grupo'}), 400
        if not room_name:
            return jsonify({'message': 'Por favor adicione um Nome de Sala'}), 400
        
        room_query = text("SELECT r.room_id FROM Grp_ppl_access gpa JOIN Rooms r ON r.room_id = gpa.room_id WHERE r.is_deleted = 0 AND r.room_name = :room_name").bindparams(room_name=room_name)
        room_result = con.execute(room_query).fetchone()
        if not room_result:
            return jsonify({'message': 'Sala não encontrada'}), 404
        room_id = room_result.room_id
        
        # group_id
        group_query = text("SELECT gpa.group_id FROM Grp_ppl_access gpa JOIN Grp g ON g.group_id = gpa.group_id WHERE(g.is_deleted_group = 0) AND group_name = :group_name;").bindparams(group_name=group_name)
        group_result = con.execute(group_query).fetchone()
        if not group_result:
            return jsonify({'message': 'Grupo não encontrado'}), 404
        group_id = group_result.group_id
        
        delete = text("SELECT * FROM Grp_ppl_access grp WHERE group_id = :group_id AND room_id = :room_id AND (revoked_at > NOW() OR revoked_at IS NULL );").bindparams(group_id=group_id, room_id=room_id)
        
        if  con.execute(delete).fetchone() is None:
            return jsonify({'message': 'Acesso não encontrado ou já revogado'}), 404
        
        query = text("UPDATE Grp_ppl_access SET revoked_at = CURRENT_DATE() WHERE group_id = :group_id AND room_id = :room_id;").bindparams(group_id=group_id, room_id=room_id)
        con.execute(query)
        con.commit()
        
        return jsonify({'message': 'Access revoked!'}), 200
        
@app.route('/group_access', methods=['PUT'])
@swag_from('../swagger/update_grp_access.yaml')
def update_grp_access():
    with engine.connect() as con:
        data = request.get_json()
        
        
        group_name = data.get('group_name', None)
        room_name = data.get('room_name', None)
        room_floor = data.get('floor', None)
        date = data.get('date', None)
        observations = data.get('observations', None)


        if date and datetime.fromisoformat(date) <= datetime.today():
            return jsonify({'message': 'Data está no passado, por favor insira uma data no futuro'}), 400
        
        room_check = text("SELECT room_id FROM Rooms WHERE room_name = :room_name AND is_deleted = 0").bindparams(room_name=room_name)
        room_result = con.execute(room_check).fetchone()
        if not room_result:
            return jsonify({'message': 'Sala não encontrada'}), 404
        room_id = room_result.room_id

        
        room_check_floor = text("SELECT room_id FROM Rooms WHERE room_name = :room_name AND floor = :room_floor AND is_deleted = 0").bindparams(room_name=room_name, room_floor=room_floor)
        room_floor_result = con.execute(room_check_floor).fetchone()
        if not room_floor_result:
            return jsonify({'message': 'Combinação de Sala e Andar inválido'}), 400


        group_check = text("SELECT group_id FROM Grp WHERE group_name = :group_name AND is_deleted_group = 0").bindparams(group_name=group_name)
        group_result = con.execute(group_check).fetchone()
        if not group_result:
            return jsonify({'message': 'Grupo não encontrado'}), 404
        group_id = group_result.group_id
        
        access_check = text("SELECT gpa.grp_access_id FROM Grp_ppl_access gpa JOIN Grp g ON g.group_id = gpa.group_id JOIN Rooms r ON r.room_id = gpa.room_id WHERE g.group_name = :group_name AND r.room_name = :room_name AND (gpa.revoked_at > NOW() OR gpa.revoked_at IS NULL)").bindparams(group_name=group_name, room_name=room_name)
        
        access_result = con.execute(access_check).fetchone()
        if not access_result:
            return jsonify({'message': 'Acesso não encontrado'}), 404
        
        grp_access_id = access_result.grp_access_id
        update = text("UPDATE Grp_ppl_access SET group_id = :group_id, room_id = :room_id, observations = :observations, revoked_at = :date, modified_at = NOW() WHERE grp_access_id = :grp_access_id;").bindparams(group_id=group_id, room_id=room_id, observations=observations, date=date, grp_access_id=grp_access_id)
            
        con.execute(update)
        con.commit()
        return jsonify({'message': ' updated!'}), 200

 
# ===================================== PEDRO ======================================= #
    #functionality check: pass
@app.route('/group/<group_name>', methods=['GET'])
def get_group(group_name):
    with engine.connect() as con:
        query = text("SELECT * FROM Grp WHERE group_name = :group_name AND is_deleted_group = 0 ;").bindparams(group_name=group_name)
        group = con.execute(query)
        if  con.execute(query).fetchone() is None:
            return jsonify({'message': 'Group not found'}), 404
        return jsonify([{'group_id': grp.group_id, 'group_name': grp.group_name, 'is_deleted_group': grp.is_deleted_group} for grp in group])
    #delete

#functionality check: passed 
#USE THIS AS A TEMPLATE FOR THE OTHERS
@app.route('/people_groups/<ist_number>', methods=['GET'])
def get_person_groups(ist_number):
    with engine.connect() as con:
        query = text("SELECT * FROM People WHERE ist_number =  :ist_number ;").bindparams(ist_number=ist_number)
        if  con.execute(query).fetchone() is None:
            return jsonify({'message': 'Person not found'})
        
        query_group = text("SELECT People.ist_number, People.ppl_name , Grp.group_name \
                            FROM  Members  \
                            JOIN Grp \
                                ON Members.group_id = Grp.group_id \
                            JOIN People \
                                ON Members.ist_number = People.ist_number \
                            WHERE Grp.is_deleted_group = 0 AND People.ist_number = :ist_number;").bindparams(ist_number=ist_number)

        
        if  con.execute(query_group).fetchone() is None:
            return jsonify({'message': 'Person not in any groups'})
        
        groups = con.execute(query_group)
        return jsonify([{'ist_number': group[0] ,'name': group[1], 'group_name': group[2]} for group in groups])



#functionality check: not passed    
@app.route('/group_access', methods=['GET'])
def get_groups_accesses():
    with engine.connect() as con:
        query = text("SELECT * FROM Grp_Access;")
        grp_access = con.execute(query)
        if con.execute(query).fetchone() is None:
            return jsonify({'message': 'No group accesses found'})
        return jsonify([{'group_id': grp_access.group_id, 'access_id': grp_access.access_id} for grp_access in grp_access])
    
#@app.route('/group_access', methods=['POST'])
def create_group_access():
    with engine.connect() as con:
        data = request.get_json()
        group_id = data['group_id']
        room_id = data['room_id']
        access_id = data['access_id']
        
        check = text("SELECT * FROM Grp_Access WHERE group_id = :group_id ;").bindparams(group_id=group_id)
        if con.execute(check).fetchone() is not None:
            return jsonify({'message': 'Group access already exists'})
        
        insert = text("INSERT INTO Grp_Access VALUES (:group_id, :access_id);").bindparams(group_id=group_id, access_id=access_id)
        con.execute(insert)
        con.commit()
        return jsonify({'message': 'New group access created!'})

#end of group and group access  routes


# ===================================== USERS ======================================= #


@app.route('/Users', methods=['GET'])
@swag_from('../swagger/get_users.yaml')
def get_user():
     with engine.connect() as con:
         
        query = text("""SELECT user_id, is_admin
            FROM Users;
            """)
        Result = con.execute(query)
        return jsonify([{'user_id': row[0], 'is_admin': "Sim" if row[1] else "Não"} for row in Result])

@app.route('/Users', methods=['POST'])
@swag_from('../swagger/create_users.yaml')
def create_user():
    with engine.connect() as con:
        data = request.get_json()
        
        user_id = data.get('user_id')
        passphrase = data.get('passphrase')
        is_admin = data.get('is_admin')

        if not user_id:
            return jsonify({'message': 'Por favor adicione uma identificação para o Usuário'}), 400
        if not passphrase:
            return jsonify({'message': 'Por favor adicione uma Palavra-passe'}), 400

        # Verificar se o user_id já existe
        query = text("SELECT user_id FROM Users WHERE user_id = :user_id")
        existing_user = con.execute(query, {"user_id": user_id}).fetchone()

        if existing_user:
            return jsonify({'message': 'Usuário já existente'}), 401
        
        #Hash da passphrase
        salt, hashed_passphrase = hash_password(passphrase)
        salt_hex = salt.hex()
        hashed_passphrase_hex = hashed_passphrase.hex()
        

        # Inserir novo usuário
        insert = text("INSERT INTO Users (user_id, passphrase, is_admin, is_local, salt) VALUES (:user_id, :passphrase, :is_admin, 1, :salt)")
        con.execute(insert, {"user_id": user_id, "passphrase": hashed_passphrase_hex, "salt": salt_hex, "is_admin": 1 if is_admin else 0})
        con.commit()

        return jsonify({'message': 'Novo usuário criado!'}), 200
    
@app.route('/login', methods=['POST'])
def login_get():
    user_id = request.json['user_id']
    passphrase = request.json['passphrase']
    user = User.query.filter_by(user_id=user_id).first()
    if user and user.passphrase == passphrase:
        return jsonify({'message': 'Login successful!'})
    return jsonify({'message': 'Login failed!'})    
# ===================================== ROUTE ======================================= #   
    
@app.route('/')
def root():
    return jsonify({'message': 'Hello World!'})