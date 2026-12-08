# -*- coding: utf-8 -*-
from qgis.core import QgsDataSourceUri
from qgis.core import QgsVectorLayer, QgsProject
import os
import sys


currentPath = os.path.dirname(__file__)
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/tools'))

import funjson
import funval
import funclasifica

def addCapaFinal(iface , conn , cur , database , nameBd ): #ARCHIVO ssigValidaConabio FUNCION MODIFICADA

	formato = funjson.jsonEntrada()

	sqlDelete = unicode(formato["sql"][0]["dropTable"].replace("{#param}" , unicode(nameBd)+"_Final"))
	funval.executeQuery(conn , cur , sqlDelete) 
	conn.commit()

	####################APARTADO PARA VALIDAR SI EL MISMO NUMERO DE REGISTROS INGRESADOS ES IGUAL AL MISMO DE SALIDA################

	sqlVal = "SELECT (SELECT COUNT(1) FROM \"{0}\" LIMIT 1) + (SELECT COUNT(1) FROM \"{0}_nulos\" LIMIT 1) AS total".format(unicode(nameBd))
	#print(sqlVal)
	totalOrig = funval.executeQuery(conn , cur , sqlVal) 

	sqlVal = "SELECT (SELECT COUNT(1) FROM \"{0}_validados\" LIMIT 1) + (SELECT COUNT(1) FROM \"{0}_nulos\" LIMIT 1) AS total".format(unicode(nameBd))
	#print(sqlVal)
	totalSalida = funval.executeQuery(conn , cur , sqlVal)

	print ("Total de registros validados: ",  totalSalida[0][0] , " de " ,totalOrig[0][0])

	if (totalOrig[0][0] != totalSalida[0][0]):
		funval.executeQuery(conn , cur , "DROP TABLE IF EXISTS \"{0}_faltantes\"  ".format(unicode(nameBd))) 
		conn.commit()
		campos = "A.PKUID, A.geom, A.idval, A.nompais, A.nomedo, A.nommun, A.latitud, A.longitud, A.nomloc, A.caso, A.valorpais, A.valoredo, A.valormun, A.valorcab, A.cveedo, A.cvemun, A.anio, A.observa "
		queryVal = "CREATE TABLE IF NOT EXISTS \"{0}_faltantes\" AS SELECT {1} FROM \"{0}\" AS A ".format(unicode(nameBd),campos)
		queryVal += "LEFT JOIN \"{0}_validados\" AS B ON A.idval = B.idval ".format(unicode(nameBd))
		queryVal += "WHERE B.idval IS NULL"
		# print (queryVal)
		funval.executeQuery(conn , cur , queryVal) 
		funval.executeQuery(conn , cur , unicode(formato["sql"][0]["selectRecover"].replace("{#param}" , unicode(nameBd)+ "_faltantes" )) )
		conn.commit()

	####################TERMINA APARTADO################


	sqlCreate = 'CREATE TABLE "'+unicode(nameBd)+ '_Final" AS '
	sqlCreate += formato["sql"][0]["selectJoin"] + " "
	sqlCreate +='FROM "'+unicode(nameBd)+'" AS A INNER JOIN "'+unicode(nameBd)+'_validados" AS B '
	sqlCreate +='ON A.idval == B.idval '
	funval.executeQuery(conn , cur , sqlCreate) 
	conn.commit()

	sqlTable = funval.executeQuery(conn , cur , formato["sql"][0]["selectMasterTable"])
	for row in sqlTable:
		if( row[0] == unicode(nameBd)+ '_nulos'):
			sqlInsert = 'INSERT INTO "'+unicode(nameBd)+ '_Final" ( idval, nompais, nomedo, nommun, nomloc, latitud, longitud , pval, observa) '
			sqlInsert += 'SELECT idval, nompais, nomedo, nommun, nomloc, latitud, longitud , \'NO PROCESADO\' , \'SIN COORDENADAS\' FROM  "'+unicode(nameBd)+ '_nulos" '
			# print (sqlInsert)
			funval.executeQuery(conn , cur , sqlInsert)

	conn.commit()

	funval.executeQuery(conn , cur , formato["sql"][0]["deleteDupli"].replace("{#param}" , unicode(nameBd)+ "_Final")) 
	funval.executeQuery(conn , cur , "UPDATE \"{0}_Final\" SET \"pval\" = replace(\"pval\",'WSNIBCA','W')".format(unicode(nameBd)) )
	funval.executeQuery(conn , cur , "UPDATE \"{0}_Final\" SET \"pval\" = replace(\"pval\",'WSNIB','W')".format(unicode(nameBd)) )

	funval.executeQuery(conn , cur , unicode(formato["sql"][0]["valDropTable"].replace("tabla_{#param}" , unicode(nameBd)+"_validados")))
	result = funval.executeQuery(conn , cur , str(formato["sql"][0]["selectRecover"].replace("{#param}" , str(nameBd)+ "_Final" )) )  
	#print("Recover result:", result)  
	conn.commit()

	uri = QgsDataSourceUri()
	uri.setDatabase(database)
	uri.setDataSource('', nameBd+'_Final', 'geom')
	iface.addVectorLayer(uri.uri(), nameBd+'_Final', 'spatialite')

	# ####################AGREGAR CAPA DE REGISTROS FALTANTES QUE NO SE VALIDARON POR ERROR################

	if (totalOrig[0][0] != totalSalida[0][0]):
		funval.mensajeTexto("Los siguientes registros no fueron incorporados al layer final, revisarlos" , "Falta de registros")
		uri = QgsDataSourceUri()
		uri.setDatabase(database)
		uri.setDataSource('', nameBd+'_faltantes', 'geom')
		iface.addVectorLayer(uri.uri(), nameBd+'_faltantes', 'spatialite')

	conn.commit()

def actualizaPval(conn , cur , mapas , valmuni , validacion , nameBd , pathDir , casoval):
	
	formato = funjson.jsonEntrada()

	sqlUpdate = 'UPDATE  "tabla_'+unicode(mapas ["cveMapa"])+'" SET '

	if valmuni["proceso"] == "paisValMar":
		casos = {
			"Caso 1": ("VALIDO", "NO VALIDO", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("VALIDO", "NO VALIDO", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 3": ("VALIDO", "SIN INFORMACIÓN", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 4": ("SIN INFORMACIÓN", "SIN INFORMACIÓN", "SIN INFORMACIÓN", "NO PROCESADO")
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]

			if casoval == "Caso 4":
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , cveedo = NULL, edo_sa = NULL, cvemun = NULL, mun_sa = NULL , pval = "{sufijo}"'
			else:
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , cveedo = NULL, edo_sa = NULL, cvemun = NULL, mun_sa = NULL , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif (valmuni["proceso"]  == "muniVal"):
		casos = {
			"Caso 1": ("VALIDO", "VALIDO", "VALIDO", valmuni["pval"]),
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]
			sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif (valmuni["proceso"]  == "muniValB"):
		casos = {
			"Caso 1": ("VALIDO", "VALIDO", "VALIDO B", valmuni["pval"]),
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]
			sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , distmuni = distancia , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'


	elif (valmuni["proceso"]  == "edoVal"):
		casos = {
			"Caso 1": ("VALIDO", "VALIDO", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("VALIDO", "VALIDO", "SIN INFORMACIÓN", valmuni["pval"]),
			#"Caso 3": ("VALIDO", "SIN INFORMACIÓN", "SIN INFORMACIÓN", valmuni["pval"]),
			#"Caso 4": ("NO VALIDO", "NO VALIDO", "NO VALIDO", "_no valido")
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]
			sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif (valmuni["proceso"]  == "edoValB"):
		casos = {
			"Caso 1": ("VALIDO", "VALIDO B", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("VALIDO", "VALIDO B", "SIN INFORMACIÓN", valmuni["pval"]),
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]
			sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , distedo = distancia, pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif (valmuni["proceso"]  == "paisVal"):
		casos = {
			"Caso 1": ("VALIDO", "NO VALIDO", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("VALIDO", "NO VALIDO", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 3": ("VALIDO", "SIN INFORMACIÓN", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 4": ("SIN INFORMACIÓN", "SIN INFORMACIÓN", "SIN INFORMACIÓN", "NO PROCESADO")
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]

			if casoval == "Caso 4":
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{sufijo}"'
			else:
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif (valmuni["proceso"]  == "paisValB" or valmuni["proceso"]  == "paisValMarB"):
		casos = {
			"Caso 1": ("VALIDO B", "NO VALIDO", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("VALIDO B", "NO VALIDO", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 3": ("VALIDO B", "SIN INFORMACIÓN", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 4": ("SIN INFORMACIÓN", "SIN INFORMACIÓN", "SIN INFORMACIÓN", "NO PROCESADO")
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]

			if casoval == "Caso 3":
				#sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , cveedo = NULL, edo_sa = NULL, cvemun = NULL, mun_sa = NULL , distpais = distancia , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , distpais = distancia , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

			else:
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , distpais = distancia, pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	elif valmuni["proceso"] in ("paisNoVal", "paisNoValMar", "paisNoValW", "paisNoValMarW", "faltantes"):
		casos = {
			"Caso 1": ("NO VALIDO", "NO VALIDO", "NO VALIDO", valmuni["pval"]),
			"Caso 2": ("NO VALIDO", "NO VALIDO", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 3": ("NO VALIDO", "SIN INFORMACIÓN", "SIN INFORMACIÓN", valmuni["pval"]),
			"Caso 4": ("SIN INFORMACIÓN", "SIN INFORMACIÓN", "SIN INFORMACIÓN", "NO PROCESADO")
		}

		if casoval in casos:
			pais, edo, mun, sufijo = casos[casoval]
			
			if casoval == "Caso 4":
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{sufijo}"'
			else:
				sqlUpdate += f'valpais = "{pais}" , valedo = "{edo}" , valmun = "{mun}" , pval = "{mapas["abrev"]}{sufijo}{mapas["anio"]}"'

	resql = funval.executeQuery(conn , cur , sqlUpdate)
	conn.commit()
	#print(valmuni["proceso"] , sqlUpdate)

	if (valmuni["proceso"]  == "paisValMarB"):

		table_name = f"tabla_{str(mapas['cveMapa'])}"
		pvalTbl = unicode(mapas['abrev']+sufijo.replace('B','')+mapas['anio'])
		sqlUpdate = f'''UPDATE "{table_name}" SET valpais = "VALIDO", distpais = NULL, pval = "{pvalTbl}" WHERE distpais = 0.0'''

		funval.executeQuery(conn, cur, sqlUpdate)
		conn.commit()
		#print(sqlUpdate)

def calculaDistEdoPais(conn, cur, mapas, valmuni, validacion, nameBd, pathDir, casoval, radioBuffer, valPosicion):

	formato = funjson.jsonEntrada()

	if (mapas["abrev"] == "MX" and casoval != "Caso 4"):

		if (valmuni["proceso"] == "muniValB"):

			## Calculamos la distancia para estado
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM \"" + unicode(valmuni["dataBase"]) + "\" AS A JOIN \"" + unicode(mapas['cveMapa']) + "\" AS B ON A.cveedo = B.cveedo ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"

			#sqlite = funval.executeQuery(conn, cur, sqlSelect)
			#print(sqlSelect)

			registros = funval.executeQuery(conn, cur, sqlSelect)

			if registros:

				for idval, cvepais, pais, cveedo, edo, dist in registros:

					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas["cveMapa"]))
					sqlUpdate += "distedo = '{0}', valedo = '{1}' WHERE idval = '{2}' ".format(
						unicode(dist), unicode("VALIDO B"), unicode(idval)
					)

					#print(sqlUpdate)
					funval.executeQuery(conn, cur, sqlUpdate)

			conn.commit()

			### Contemplar la ZEE ya sea para mexico o SF
			mapaZEE = formato["valdiv"][0]["tipos"][0]["marino"][0]["cveMapa"]

			## Calculamos la distancia para pais
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM \"" + unicode(valmuni["dataBase"]) + "\" AS A JOIN \"" + unicode(mapas['cveMapa']) + "\" AS B ON A.cvepais = B.cvepais "
			sqlSelect += "WHERE NOT EXISTS (SELECT 1 FROM \"" + unicode(mapaZEE) + "\" AS Z WHERE ST_Intersects(A.geom, Z.geom)) ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"

			#sqlite = funval.executeQuery(conn, cur, sqlSelect)
			#print(sqlSelect)

			registros = funval.executeQuery(conn, cur, sqlSelect)

			if registros:

				for idval, cvepais, pais, dist in registros:

					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas["cveMapa"]))
					sqlUpdate += "distpais = '{0}', valpais = '{1}' WHERE idval = '{2}' ".format(
						unicode(dist), unicode("VALIDO B"), unicode(idval)
					)

					funval.executeQuery(conn, cur, sqlUpdate)

			conn.commit()

		elif (valmuni["proceso"] == "edoValB"):

			## Calculamos la distancia para pais
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM \"" + unicode(valmuni["dataBase"]) + "\" AS A JOIN \"" + unicode(mapas['cveMapa']) + "\" AS B ON A.cvepais = B.cvepais ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"

			#sqlite = funval.executeQuery(conn, cur, sqlSelect)
			#print(sqlSelect)

			registros = funval.executeQuery(conn, cur, sqlSelect)

			if registros:

				for idval, cvepais, pais, dist in registros:

					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas["cveMapa"]))
					sqlUpdate += "distpais = '{0}', valpais = '{1}' WHERE idval = '{2}' ".format(
						unicode(dist), unicode("VALIDO B"), unicode(idval)
					)

					funval.executeQuery(conn, cur, sqlUpdate)

			conn.commit()

			### Contemplar la ZEE ya sea para mexico o SF
			mapaZEE = formato["valdiv"][0]["tipos"][0]["marino"][0]["cveMapa"]

			## Calculamos la distancia para pais
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM \"" + unicode(valmuni["dataBase"]) + "\" AS A JOIN \"" + unicode(mapas['cveMapa']) + "\" AS B ON A.cvepais = B.cvepais "
			sqlSelect += "WHERE EXISTS (SELECT 1 FROM \"" + unicode(mapaZEE) + "\" AS Z WHERE ST_Intersects(A.geom, Z.geom)) ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"

			#sqlite = funval.executeQuery(conn, cur, sqlSelect)
			#print(sqlSelect)

			registros = funval.executeQuery(conn, cur, sqlSelect)

			if registros:

				for idval, cvepais, pais, dist in registros:

					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas["cveMapa"]))
					sqlUpdate += "distpais = NULL, valpais = '{0}' WHERE idval = '{1}'".format(
						unicode("VALIDO"), unicode(idval)
					)

					funval.executeQuery(conn, cur, sqlUpdate)

			conn.commit()

			if (casoval == "Caso 1"):

				## Calculamos la distancia para municipio
				sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
				sqlSelect += "FROM \"" + unicode(valmuni["dataBase"]) + "\" AS A JOIN \"" + unicode(mapas['cveMapa']) + "\" AS B ON A.cvemun = B.cvemun ) "
				sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"

				#sqlite = funval.executeQuery(conn, cur, sqlSelect)
				#print(sqlSelect)

				registros = funval.executeQuery(conn, cur, sqlSelect)

				if registros:

					for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in registros:

						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas["cveMapa"]))
						sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}' AND distmuni IS NULL AND valmun = 'NO VALIDO'".format(
							unicode(dist), unicode(idval)
						)

						funval.executeQuery(conn, cur, sqlUpdate)

				conn.commit()

def calMenorDist(conn , cur , mapas , valmuni , validacion , nameBd  , pathDir , casoval , radioBuffer, valPosicion):

	formato = funjson.jsonEntrada()

	#print(valmuni["proceso"])

	if(valmuni["proceso"]  == "paisValMar"):

		if(casoval == "Caso 1"):

			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "NO VALIDO") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()
			#print(sqldelete)
			## Calculamos la distancia para estado
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["cveMapa"])+"' AS B ON A.cveedo = B.cveedo ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 
			#print(sqlSelect)

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 
			conn.commit()

			## Calculamos la distancia para municipio
			sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect2 += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["cveMapa"])+"' AS B ON A.cveedo = B.cveedo AND A.cvemun =  B.cvemun ) "
			sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 
			#print(sqlSelect)

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:

				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					#print("L331", sqlUpdate)
					funval.executeQuery(conn , cur , sqlUpdate) 
			conn.commit()

		if(casoval == "Caso 2"):
			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "SIN INFORMACIÓN") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["cveMapa"])+"' AS B ON A.cveedo = B.cveedo ) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 
			#print("Linea 272: " , sqlSelect)

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					#print(sqlUpdate)
					funval.executeQuery(conn , cur , sqlUpdate) 

	elif(valmuni["proceso"]  == "muniValB"):

		if(casoval == "Caso 1"):

			sqlDelete = "DELETE FROM 'tabla_"+unicode(mapas ["cveMapa"])+"' WHERE rowid NOT IN (SELECT MIN(rowid) FROM 'tabla_"+unicode(mapas ["cveMapa"])+"'  GROUP BY idval)"
			funval.executeQuery(conn , cur , sqlDelete)
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , 'validacionpe'))
			conn.commit()

			sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , valmuni["dataBase"]))+" "
			sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
			sqLite += " WHERE idval IN (SELECT idval  FROM  'tabla_"+unicode(mapas ["cveMapa"])+"') ORDER BY idval ASC"
			resql = funval.executeQuery(conn , cur , sqLite)
			conn.commit()

			sqlSelect = "SELECT A.idval, A.latitud, A.longitud FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["marino"][0]["cveMapa"])+"' AS B "
			sqlSelect += "ON ST_Intersects(A.geom, B.geom) "
			sqlSelect += "WHERE B.zee = 'ZEEB_MARINA' AND A.cvepais = B.cvepais AND "
			sqlSelect += "A.idval IN (SELECT idval FROM 'tabla_"+unicode(mapas ["cveMapa"])+"')"
			#print(sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, latitud, longitud in sqlite:

				sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
				sqlUpdate += "valedo = '{0}' WHERE idval = '{1}'".format(unicode("VALIDO B"),unicode(idval))
				#print(sqlUpdate)
				funval.executeQuery(conn , cur , sqlUpdate)

				sqLite = formato["sql"][0]["insertIntoGeom"].replace("{#param}", 'validacionpe') + " "
				sqLite += formato["sql"][0]["selectTable"].replace("{#param}", nameBd)
				sqLite += " WHERE idval = '"+unicode(idval)+"'"

				resql = funval.executeQuery(conn, cur, sqLite)
				conn.commit()

			# Calculamos y actualizamos las disntancias a estado
			sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect2 += "FROM 'validacionpe' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
			sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print(sqlSelect2)
			sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 


			if(validacion == "Mexico"):

				funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , 'validacionpe'))
				conn.commit()

				sqlSelect = f"""SELECT A.idval, A.latitud, A.longitud FROM "{valmuni['dataBase']}" AS A JOIN "internacional" AS B ON ST_Intersects(A.geom, B.geom) = 1 WHERE A.idval IN (SELECT idval FROM "tabla_{mapas['cveMapa']}") """
				#print(sqlSelect)
				sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

				for idval, latitud, longitud in sqlite:

					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "valpais = '{0}', valedo = '{1}' WHERE idval = '{2}'".format(unicode("VALIDO B"),unicode("VALIDO B"),unicode(idval))
					#print(sqlUpdate)
					funval.executeQuery(conn , cur , sqlUpdate)

					sqLite = formato["sql"][0]["insertIntoGeom"].replace("{#param}", 'validacionpe') + " "
					sqLite += formato["sql"][0]["selectTable"].replace("{#param}", nameBd)
					sqLite += " WHERE idval = '"+unicode(idval)+"'"

					resql = funval.executeQuery(conn, cur, sqLite)
					conn.commit()

				# Calculamos y actualizamos las disntancias a estado
				sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect2 += "FROM 'validacionpe' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
				sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print(sqlSelect2)
				sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						funval.executeQuery(conn , cur , sqlUpdate) 


				# Calculamos y actualizamos las disntancias a pais
				sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect2 += "FROM 'validacionpe' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais ) "
				sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print(sqlSelect2)
				sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distpais = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						funval.executeQuery(conn , cur , sqlUpdate) 

				funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , 'validacionpe'))
				conn.commit()

	elif(valmuni["proceso"]  == "edoVal"):

		if(casoval == "Caso 1"):

			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "VALIDO" AND valmun = "NO VALIDO") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print("Linea 318: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 

	elif(valmuni["proceso"]  == "edoValB"):

		if(casoval == "Caso 1"):

			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "VALIDO B" AND valmun = "NO VALIDO") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print("Linea 340: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 


		if(casoval == "Caso 1" or casoval == "Caso 2"):

			sqlDelete = "DELETE FROM 'tabla_"+unicode(mapas ["cveMapa"])+"' WHERE rowid NOT IN (SELECT MIN(rowid) FROM 'tabla_"+unicode(mapas ["cveMapa"])+"'  GROUP BY idval)"
			funval.executeQuery(conn , cur , sqlDelete)
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
			conn.commit()
			
			sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , valmuni["dataBase"]))+" "
			sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
			sqLite += " WHERE idval IN (SELECT idval  FROM  'tabla_"+unicode(mapas ["cveMapa"])+"') ORDER BY idval ASC"
			resql = funval.executeQuery(conn , cur , sqLite)
			conn.commit()

			if(validacion == "Mexico"):

				sqlSelect = "UPDATE 'tabla_"+unicode(mapas ["cveMapa"])+"' SET valpais = 'VALIDO B' , distpais = ( SELECT distancia_minima FROM ( SELECT A.idval, "
				sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal)))) AS distancia_minima, "
				sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal))) ASC) as row_num "
				sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo "
				sqlSelect += "AND A.idval IN (SELECT A.idval FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN 'internacional' AS B ON ST_Intersects(A.geom, B.geom) ) "
				sqlSelect += "AND ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+"  ) AS sub "
				sqlSelect += "WHERE sub.row_num = 1 AND sub.idval = tabla_"+unicode(mapas ["cveMapa"])+".idval) "
				sqlSelect += "WHERE idval IN (SELECT A.idval FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo "
				sqlSelect += " AND A.idval IN ( SELECT A.idval FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN 'internacional' AS B ON ST_Intersects(A.geom, B.geom) ) "
				sqlSelect += " AND ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+" ) "
				#print(sqlSelect)
				funval.executeQuery(conn , cur , sqlSelect)
				conn.commit()

	elif(valmuni["proceso"]  == "paisVal"):

		if(casoval == "Caso 1"):
			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "NO VALIDO") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			# Calculamos y actulizamos las distancia a municipio
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print("Linea 392: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 


			# Calculamos y actualizamos las disntancias a estado
			sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect2 += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
			sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print("Linea 408: " , sqlSelect)
			sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate) 

		if(casoval == "Caso 2"):
			
			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "SIN INFORMACIÓN") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print("Linea 513: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					#print(sqlUpdate)
					funval.executeQuery(conn , cur , sqlUpdate) 

	elif(valmuni["proceso"]  == "paisValB"):

		if casoval in ("Caso 1" , "Caso 2", "Caso 3"):

			sqlDelete = "DELETE FROM 'tabla_"+unicode(mapas ["cveMapa"])+"' WHERE rowid NOT IN (SELECT MIN(rowid) FROM 'tabla_"+unicode(mapas ["cveMapa"])+"'  GROUP BY idval)"
			funval.executeQuery(conn , cur , sqlDelete)
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
			conn.commit()

			sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , valmuni["dataBase"]))+" "
			sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
			sqLite += " WHERE idval IN (SELECT idval  FROM  'tabla_"+unicode(mapas ["cveMapa"])+"') ORDER BY idval ASC"
			#print(sqLite)
			resql = funval.executeQuery(conn , cur , sqLite)
			conn.commit()

			sqlSelect = "SELECT A.idval, A.cvepais FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["marino"][0]["cveMapa"])+"' AS B "
			sqlSelect += "ON ST_Intersects(A.geom, B.geom) "
			#sqlSelect += "WHERE B.zee = 'ZEEB_MARINA' AND A.cvepais = B.cvepais AND "
			sqlSelect += "WHERE A.cvepais = B.cvepais AND "
			sqlSelect += "A.idval IN (SELECT idval FROM 'tabla_"+unicode(mapas ["cveMapa"])+"')"
			sqlite =   funval.executeQuery(conn , cur , sqlSelect)
			#print(sqlSelect)

			# Construir nombre de tabla de forma segura
			table_name = f"tabla_{str(mapas['cveMapa'])}"

			# Preparar valor común
			pval = mapas["abrev"] + valmuni["pval"].replace("B", "") + mapas["anio"]

			for idval, _ in sqlite:  # Ignoramos cvepais si no se usa

			    if casoval == "Caso 3":
			        sqlUpdate = f''' UPDATE "{table_name}" SET valpais = ?, pval = ?, cveedo = NULL, edo_sa = NULL,  cvemun = NULL,  mun_sa = NULL, distpais = NULL WHERE idval = ? '''
			    else:
			        sqlUpdate = f''' UPDATE "{table_name}" SET valpais = ?, pval = ?, distpais = NULL WHERE idval = ?  '''

			    params = ("VALIDO", pval, idval)

			    #print(sqlUpdate)
			    funval.executeQuery(conn, cur, sqlUpdate, params)

			# Commit una sola vez (mejor rendimiento)
			conn.commit()

			if(casoval == "Caso 1"):
				
				# sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE rowid NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "NO VALIDO") '
				# sqlite =   funval.executeQuery(conn , cur , sqldelete) 
				# conn.commit()

				# Calculamos y actulizamos las distancia a municipio
				sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
				sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print("Linea 392: " , sqlSelect)
				sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
					#print(idval, cvepais, pais, cveedo, edo, cvemun, mun, dist)
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						#print(sqlUpdate)
						funval.executeQuery(conn , cur , sqlUpdate)

				conn.commit() 


				# Calculamos y actualizamos las disntancias a estado
				sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect2 += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
				sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print("Linea 408: " , sqlSelect2)
				sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
					#print(idval, cvepais, pais, cveedo, edo, cvemun, mun, dist)
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						#print(sqlUpdate)
						funval.executeQuery(conn , cur , sqlUpdate) 

				conn.commit()

			if(casoval == "Caso 2"):
				

				# Calculamos y actualizamos las disntancias a estado
				sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect2 += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
				sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print("Linea 622: " , sqlSelect2)
				sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
					#print(idval, cvepais, pais, cveedo, edo, cvemun, mun, dist)
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						#print(sqlUpdate)
						funval.executeQuery(conn , cur , sqlUpdate) 

				conn.commit()

	elif(valmuni["proceso"]  == "paisValMarB"):

		if casoval in ("Caso 1" , "Caso 2", "Caso 3"):

			sqlDelete = "DELETE FROM 'tabla_"+unicode(mapas ["cveMapa"])+"' WHERE rowid NOT IN (SELECT MIN(rowid) FROM 'tabla_"+unicode(mapas ["cveMapa"])+"'  GROUP BY idval)"
			funval.executeQuery(conn , cur , sqlDelete)
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
			conn.commit()

			sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , valmuni["dataBase"]))+" "
			sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
			sqLite += " WHERE idval IN (SELECT idval  FROM  'tabla_"+unicode(mapas ["cveMapa"])+"') ORDER BY idval ASC"
			#print(sqLite)
			resql = funval.executeQuery(conn , cur , sqLite)
			conn.commit()

		
			if(casoval == "Caso 1"):

				if(validacion == 'Mexico'):
					valPosicionNoVal1 = 0

				elif(validacion == 'SFyCA'):
					valPosicionNoVal1 = 1
				
				# sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE rowid NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "VALIDO" AND valedo = "NO VALIDO" AND valmun = "NO VALIDO") '
				# sqlite =   funval.executeQuery(conn , cur , sqldelete) 
				# conn.commit()

				# Calculamos y actulizamos las distancia a municipio
				sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicionNoVal1]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
				sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print("Linea 643: " , sqlSelect)
				sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
					#print(idval, cvepais, pais, cveedo, edo, cvemun, mun, dist)
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						#print(sqlUpdate)
						funval.executeQuery(conn , cur , sqlUpdate)

				conn.commit() 


				# Calculamos y actualizamos las disntancias a estado
				sqlSelect2 = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
				sqlSelect2 += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
				sqlSelect2 += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
				sqlSelect2 += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][valPosicionNoVal1]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
				sqlSelect2 += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
				#print("Linea 408: " , sqlSelect2)
				sqlite2 =   funval.executeQuery(conn , cur , sqlSelect2) 

				for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite2:
					#print(idval, cvepais, pais, cveedo, edo, cvemun, mun, dist)
					if dist > 0:
						sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
						sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
						#print(sqlUpdate)
						funval.executeQuery(conn , cur , sqlUpdate) 

				conn.commit()

	elif valmuni["proceso"] in ("paisNoVal", "paisNoValMar", "paisNoValW", "paisNoValMarW", "faltantes"):
		
		#print("Linea 706 ",validacion, valPosicion, valmuni["proceso"])

		if(validacion == 'Mexico' and valPosicion == 0 and valmuni["proceso"] == "faltantes"):
			indexMapa = valPosicion
		elif(validacion == 'SFyCA' and valPosicion == 0 and valmuni["proceso"] == "paisNoVal"):
			indexMapa = 1
		elif(validacion == 'SFyCA' and valPosicion == 0 and valmuni["proceso"] == "paisNoValMar"):
			indexMapa = 1
		elif(validacion == 'SFyCA' and valPosicion == 2 and valmuni["proceso"] == "paisNoValW"):
			indexMapa = 1
		elif(validacion == 'SFyCA' and valPosicion == 2 and valmuni["proceso"] == "paisNoValMarW"):
			indexMapa = 1
		elif(validacion == 'SFyCA' and valPosicion == 1 and valmuni["proceso"] == "faltantes"):
			indexMapa = valPosicion
		elif(validacion == 'Mexico' and valPosicion == 1 or valPosicion == 2):
			indexMapa = 0
		elif(validacion == 'SFyCA' and valPosicion == 1 or valPosicion == 2):
			indexMapa = 1

		#print("Linea 723 ",validacion, valPosicion, valmuni["proceso"], indexMapa)

		if(casoval == "Caso 1"):

			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "NO VALIDO" AND valedo = "NO VALIDO" AND valmun = "NO VALIDO") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			#print(sqldelete)
			conn.commit()

			# Calculamos y actulizamos las distancia a municipio
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][indexMapa]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo AND A.cvemun =  B.cvemun) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print(valmuni["proceso"])
			#print("Linea 737: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distmuni = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate)

			# Calculamos y actulizamos las distancia a estado
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][indexMapa]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND A.cveedo = B.cveedo) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print(valmuni["proceso"])
			#print("Linea 753: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate)

			# Calculamos y actulizamos las distancia a pais
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, "
			sqlSelect += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal)))) AS dist, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud as decimal))))) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][indexMapa]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais) "
			sqlSelect += "SELECT idval, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, dist FROM Distancias WHERE row_num = 1 AND dist > 0.0"
			#print(valmuni["proceso"])
			#print("Linea 769: " , sqlSelect)
			sqlite =   funval.executeQuery(conn , cur , sqlSelect) 

			for idval, cvepais, pais, cveedo, edo, cvemun, mun, dist in sqlite:
				if dist > 0:
					sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
					sqlUpdate += "distpais = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
					funval.executeQuery(conn , cur , sqlUpdate)

			conn.commit() 

		if(casoval == "Caso 2"):
			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "NO VALIDO" AND valedo = "NO VALIDO" AND valmun = "SIN INFORMACIÓN") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete) 
			conn.commit()

			#Calculamos la distancia a estado y actualizamos distedo de la tabla
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal)))) AS distancia, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal))) ASC) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][indexMapa]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais AND a.cveedo = B.cveedo) "
			sqlSelect += "SELECT idval, distancia FROM Distancias WHERE row_num = 1 ORDER BY idval ASC"
			sqlite =   funval.executeQuery(conn , cur , sqlSelect)
			#print(sqlSelect)

			for idval, dist in sqlite:
				sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
				sqlUpdate += "distedo = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
				funval.executeQuery(conn , cur , sqlUpdate)

		if(casoval == "Caso 3"):
			sqldelete = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'"  WHERE idval NOT IN (SELECT idval FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE valpais = "NO VALIDO" AND valedo = "SIN INFORMACIÓN" AND valmun = "SIN INFORMACIÓN") '
			sqlite =   funval.executeQuery(conn , cur , sqldelete)
			#print(sqldelete) 
			conn.commit()

		if casoval in ("Caso 2", "Caso 3"):

			#Calculamos la distancia a pais y actualizamos distpais de la tabla_sqldelete Si es para México
			sqlSelect = "WITH Distancias AS ( SELECT A.idval, (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal)))) AS distancia, "
			sqlSelect += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal))) ASC) as row_num "
			sqlSelect += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(formato["valdiv"][0]["tipos"][indexMapa]["terrestre"][0]["cveMapa"])+"' AS B ON A.cvepais = B.cvepais) "
			sqlSelect += "SELECT idval, distancia FROM Distancias WHERE row_num = 1 ORDER BY idval ASC"
			sqlite =   funval.executeQuery(conn , cur , sqlSelect)
			#print(sqlSelect)

			for idval, dist in sqlite:
				sqlUpdate = "UPDATE \"tabla_{0}\" SET ".format(unicode(mapas ["cveMapa"]))
				sqlUpdate += "distpais = '{0}' WHERE idval = '{1}'".format(unicode(dist),unicode(idval))
				funval.executeQuery(conn , cur , sqlUpdate) 

	conn.commit()

def codificacion(conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

    sqlSelect = """ SELECT A.idval, A.citamapa FROM valsimple AS A WHERE A.citamapa IS NOT NULL """

    resSql = funval.executeQuery(conn , cur , sqlSelect)

    for idval, citamapa in resSql:

        txtCita = revisarCodificacion(citamapa)

        if citamapa != txtCita:

            sqlUpdate = """ UPDATE valsimple SET citamapa = ? WHERE idval = ? """
            valores = (txtCita, idval)
            cur.execute(sqlUpdate, valores)

    conn.commit()

def revisarCodificacion(texto):

    if texto is None:
        return texto

    try:
        texto = texto.encode('latin1').decode('utf-8')
    except Exception:
        pass

    reemplazos = {

        # Vocales minúsculas
        'Ã¡': 'á',  'Ã©': 'é', 'Ã­': 'í', 'Ã³': 'ó', 'Ãº': 'ú',
         # Vocales mayúsculas
        'Ã': 'Á',  'Ã‰': 'É',  'Ã': 'Í',  'Ã“': 'Ó', 'Ãš': 'Ú',

        # Ñ
        'Ã±': 'ñ', 'Ã‘': 'Ñ',
         # Ü
        'Ã¼': 'ü', 'Ãœ': 'Ü',
    }

    for malo, bueno in reemplazos.items():
        texto = texto.replace(malo, bueno)

    return texto

def insertDataGeom (sqliteDatabase , conn , cur , mapas , valmuni , validacion , nameBd , radioBuffer , tipo , casoval):

	formato = funjson.jsonEntrada()
	valido = False
	#print("Linea 52 ", formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"][0 : len(valmuni["dataBase"]) - 1 ]))
	funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
	conn.commit()
	
	sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , valmuni["dataBase"]))+" "
	sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
	sqLite += " WHERE idval NOT IN (SELECT idval  FROM  'valsimple') ORDER BY idval ASC"
	resql = funval.executeQuery(conn , cur , sqLite)
	#print(sqLite)
	# print("L 880" ,resql)
	conn.commit()

	#return True #Eliminar esta linea

	sqlcount = ""+unicode(formato["sql"][0]["selectCountTable"].replace("{#param}" , valmuni["dataBase"]))+" "
	#print(sqlcount)
	resSql = funval.executeQuery(conn , cur , sqlcount)
	conn.commit()

	if(resSql[0][0] != 0): 
		#print(sqlcount, resSql[0][0] , valmuni["proceso"], 'tabla_' + unicode(mapas ["cveMapa"]) )
		#print("L-1209", sqlcount, resSql[0][0] , tipo, valmuni["proceso"])

		#valDatabase = valmuni["dataBase"]
		#valmuni["dataBase"] = valmuni["dataBase"][0 : len(valmuni["dataBase"]) - 1 ]

		if (tipo == "intersect" ):
			intersect(conn , cur , mapas , valmuni , validacion , nameBd , casoval)

		elif  (tipo == "buffer" ):

			# if(valmuni["proceso"]  == "paisValB" and casoval != "Caso 4"):
			# 	sqlDetele = 'DELETE FROM "'+unicode(valmuni["dataBase"])+'" WHERE idval NOT IN (SELECT idval FROM "'+valmuni["dataBase"]+'" as A JOIN   "internacional" AS B ON  ST_Contains(B.geom , A.geom)= 1)'
			# 	print(sqlDetele)
			# 	funval.executeQuery(conn , cur , sqlDetele)
			# 	conn.commit()

			valMunicipio(conn , cur , mapas , valmuni , validacion , nameBd , radioBuffer , casoval)

		resCount1 = funval.executeQuery(conn , cur , "SELECT COUNT(*) FROM 'tabla_" + unicode(mapas ["cveMapa"]) + "' ")
		#print("SELECT COUNT(*) FROM 'tabla_" + unicode(mapas ["cveMapa"]) + "' ") 
		#print(resCount1)
		if(resCount1[0][0]  == 0):
			return False
		else:
			return True

def insertDataGeomCaso4(database , conn , cur , mapas   , nameBd , radioBuffer):

	formato = funjson.jsonEntrada()
	valido = False
	funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem"))
	conn.commit()
	
	sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , "validacionpem"))+" "
	sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
	
	if (mapas["cveMapa"] in ["muni_2024gw"]):
		sqLite += " ORDER BY idval ASC"
	else:
		sqLite += " WHERE idval NOT IN (SELECT idval  FROM  'valsimple') ORDER BY idval ASC"
	#print(sqLite)
	resql = funval.executeQuery(conn , cur , sqLite)
	conn.commit()

	sqlcount = ""+unicode(formato["sql"][0]["selectCountTable"].replace("{#param}" , "validacionpem"))+" "
	resSql = funval.executeQuery(conn , cur , sqlcount)
	conn.commit()

	if(resSql[0][0] != 0): 

		#print(mapas["cveMapa"] )

		formato = funjson.jsonEntrada()
		funval.executeQuery(conn , cur , formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas["cveMapa"])))
		conn.commit()

		sqlCreate = "CREATE TABLE 'tabla_"+unicode(mapas["cveMapa"])+"' AS "

		if (mapas["cveMapa"] in ["muni_2024gw", "zeegw2024", "sfyca", "vzeesf1gw_3"]):
		    sqlCreate += "SELECT A.idval, A.nompais, A.nomedo, A.nommun, B.cvepais, B.pais_sa, B.cveedo, B.edo_sa, B.cvemun, B.mun_sa, B.citamapa, "

		elif (mapas["cveMapa"] in ["gadm36_1_EdoMun"]):
		    sqlCreate += "SELECT A.idval, A.nompais, A.nomedo, A.nommun, B.pais_sa, B.edo_sa, B.mun_sa, B.citamapa, "

		elif (mapas["cveMapa"] in ["zee_mundial"]):
		    sqlCreate += "SELECT A.idval, A.nompais, A.nomedo, A.nommun, B.pais_sa, B.observacio AS observa, B.citamapa, "

		sqlCreate += "'SIN INFORMACIÓN' AS valpais, 'SIN INFORMACIÓN' AS valedo, 'SIN INFORMACIÓN' AS valmun, 'NO PROCESADO' AS pval "

		sqlCreate += "FROM 'validacionpem' AS A "
		sqlCreate += "JOIN '"+unicode(mapas["cveMapa"])+"' AS B "
		sqlCreate += "ON ST_Intersects(A.geom, B.geom) = 1 "

		#print(sqlCreate)
		resSql =  funval.executeQuery(conn , cur , sqlCreate)
		funval.crearColumnas (conn , cur , mapas , "" , "" , nameBd)
		conn.commit()


		resCount1 = funval.executeQuery(conn , cur , "SELECT COUNT(*) FROM 'tabla_" + unicode(mapas ["cveMapa"]) + "' ")

		if(resCount1[0][0]  == 0):
			return False
		else:
			return True

def insertDataSpatial (conn , cur , nameDB , nameTable ,  casoval):

	sql = funjson.jsonEntrada()

	funval.executeQuery(conn , cur , sql["sql"][0]["deleteTable"].replace("{#param}" , nameTable)) 
	conn.commit()

	sqLite = sql["sql"][0]["insertIntoGeom"].replace("{#param}" , nameTable ) + " "
	sqLite += sql["sql"][0]["selectAllTable"].replace("{#param}" , nameDB ).replace("{#caso}" , casoval )
	#print (sqLite)

	funval.executeQuery(conn , cur , sqLite) 
	

	sqLite = ""+unicode(sql["sql"][0]["selectCountTable"].replace("{#param}" , nameTable))+" "
	resSql = funval.executeQuery(conn , cur , sqLite)
	conn.commit()
	#print (sqLite , resSql)

	if(resSql[0][0] != 0): 
		return True
	else:
		return False

def intersect(conn , cur , mapas , valmuni , validacion , nameBd  , casoval): 

	formato = funjson.jsonEntrada()
	funval.executeQuery(conn , cur , formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas["cveMapa"])))
	conn.commit()

	sqlCreate = "CREATE TABLE 'tabla_"+unicode(mapas ["cveMapa"])+"' AS "
	
	if(valmuni["proceso"] == "paisNoValW"):
		sqlCreate += "SELECT A.idval , A.nompais,  A.nomedo ,A.nommun, B.pais_sa, B.edo_sa, B.mun_sa, B.citamapa "

	elif(valmuni["proceso"] == "paisNoValMarW"):
		sqlCreate += "SELECT A.idval , A.nompais,  A.nomedo ,A.nommun, B.PAIS_SA AS pais_sa , B.ZONAMAP AS observa , B.citamapa "

	else:
		sqlCreate += "SELECT A.idval , A.nompais,  A.nomedo ,A.nommun, B.cvepais , B.pais_sa ,  B.cveedo ,  B.edo_sa  ,  B.cvemun ,  B.mun_sa, B.citamapa  "
	
	sqlCreate += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON ST_Intersects(A.geom, B.geom) = 1 "
	#sqlCreate += "AND ST_Intersects(A.geom, B.geom) = 1 AND B.ROWID IN (SELECT ROWID FROM SpatialIndex WHERE f_table_name = '"+unicode(mapas ["cveMapa"])+"' "
	#sqlCreate += "AND search_frame = A.geom ) "
	

	if(valmuni["proceso"] == "paisValMar" and casoval != "Caso 4"):
		sqlCreate += "WHERE B.zee = 'ZEE' AND A.cvepais = B.cvepais " #LIMIT 1"

	elif(valmuni["proceso"] == "muniVal"):
		sqlCreate += "WHERE A.cvepais = B.cvepais AND A.cveedo =  B.cveedo AND A.cvemun =  B.cvemun"

	elif(valmuni["proceso"] == "edoVal"):
		sqlCreate += "WHERE A.cvepais = B.cvepais AND A.cveedo =  B.cveedo "

	elif(valmuni["proceso"] == "paisVal" and casoval != "Caso 4"):
		sqlCreate += "WHERE A.cvepais = B.cvepais "

	resSql =  funval.executeQuery(conn , cur , sqlCreate)
	# print(valmuni["proceso"], sqlCreate)
	# print(resSql)
	funval.crearColumnas (conn , cur , mapas , valmuni , validacion , nameBd)
	conn.commit()

def intersectMasActual(conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	formato = funjson.jsonEntrada()

	dbColumn = ["cvepais_actual" ,"pais_actual" , "cveedo_actual" ,  "edo_actual" ,  "cvemun_actual" ,  "mun_actual" ]
	nameColumn = funval.executeQuery(conn , cur , unicode(formato["sql"][0]["valPragmaTable"].replace("{#param}" , "valsimple")))
	name = [member[1] for member in nameColumn]

	for inserColum in dbColumn:
		if(inserColum not in name):
			funval.executeQuery(conn , cur , "ALTER TABLE 'valsimple'  ADD "+unicode(inserColum)+" TEXT(255) ")

	conn.commit()

	funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem"))
	conn.commit()

	if(validacion == 'Mexico'): 
		
		sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , "validacionpem"))+" "
		sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
		sqLite += " WHERE idval IN (SELECT idval  FROM  'valsimple' WHERE pval NOT LIKE '%2024%') ORDER BY idval ASC"
		resql = funval.executeQuery(conn , cur , sqLite)
		conn.commit()
		#print(sqLite)

		slqSelect = "SELECT A.idval, B.cvepais , B.pais_sa ,  B.cveedo ,  B.edo_sa  ,  B.cvemun ,  B.mun_sa "
		slqSelect += "FROM '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["cveMapa"])+"' AS B JOIN   'validacionpem' AS A WHERE ST_Intersects(A.geom , B.geom) = 1  "
		resSql = funval.executeQuery(conn , cur , slqSelect)
		#print (slqSelect)

		for idval, cvepais, pais, cveedo, edo, cvemun,  muni in resSql:
			sqlUpdate = "UPDATE 'valsimple'  SET 'cvepais_actual' = \""+unicode(cvepais)+"\" , "
			sqlUpdate += "'pais_actual' = \""+unicode(pais)+"\",  'cveedo_actual' = \""+unicode(cveedo)+"\" , "
			sqlUpdate += "'edo_actual' = \""+unicode(edo)+"\",  'cvemun_actual' = \""+unicode(cvemun)+"\" , "
			sqlUpdate += "'mun_actual' = \""+unicode(muni)+"\"  WHERE idval = \""+unicode(idval)+"\" "
			funval.executeQuery(conn , cur , sqlUpdate)

		conn.commit()

def marinaCostera(conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem"))
	conn.commit()

	sqLite = ""+unicode(formato["sql"][0]["insertIntoGeom"].replace("{#param}" , "validacionpem"))+" "
	sqLite += formato["sql"][0]["selectTable"].replace("{#param}" ,  nameBd )
	sqLite += " WHERE idval IN (SELECT idval  FROM  'valsimple') ORDER BY idval ASC"
	resql = funval.executeQuery(conn , cur , sqLite)
	conn.commit()

	pvalOberva = "MARINA COSTERA 2 KM, ZONA ECONOMICA EXCLUSIVA"

	slqSelect = "SELECT A.idval, B.zee , B.pais_sa "
	slqSelect += "FROM '"+unicode(formato["valdiv"][0]["tipos"][valPosicion]["marino"][0]["cveMapa"])+"' AS B JOIN   'validacionpem' AS A WHERE ST_Intersects(A.geom , B.geom) = 1  AND  B.zee = 'ZEEB_MARINA' "
	resSql = funval.executeQuery(conn , cur , slqSelect)

	for idval, zee, pais in resSql:
		sqlUpdate = "UPDATE 'valsimple'  SET 'observa' = \""+unicode(pvalOberva)+"\" "
		sqlUpdate += "WHERE idval = \""+unicode(idval)+"\" "
		funval.executeQuery(conn , cur , sqlUpdate)
		#print(sqlUpdate)

	conn.commit()

def novalmex(conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	if(validacion == 'Mexico'): 

		idpval = "MX_no valido" + formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["anio"]

		slqSelect = "SELECT A.idval, A.pval FROM 'valsimple' AS A WHERE  A.pval like 'W%' "
		resSql = funval.executeQuery(conn , cur , slqSelect)
		#print (slqSelect)

		for idval, pval in resSql:
			sqlUpdate = "UPDATE valsimple  SET pval = \""+unicode(idpval)+"\" "
			sqlUpdate += "WHERE idval = \""+unicode(idval)+"\" "
			#print (sqlUpdate)
			funval.executeQuery(conn , cur , sqlUpdate)

		conn.commit()

	elif(validacion == 'SFyCA'): 

		idpval = "W_no valido" + formato["valdiv"][0]["tipos"][valPosicion]["terrestre"][0]["anio"]

		slqSelect = "SELECT A.idval, A.pval FROM 'valsimple' AS A WHERE  A.pval like 'MX%' "
		resSql = funval.executeQuery(conn , cur , slqSelect)
		#print (slqSelect)

		for idval, pval in resSql:
			sqlUpdate = "UPDATE valsimple  SET pval = \""+unicode(idpval)+"\" "
			sqlUpdate += "WHERE idval = \""+unicode(idval)+"\" "
			#print (sqlUpdate)
			funval.executeQuery(conn , cur , sqlUpdate)

		sqlUpdate = "UPDATE valsimple SET pval = REPLACE(pval, '2012', '2019') WHERE pval = 'W_no valido2012';"
		funval.executeQuery(conn , cur , sqlUpdate)

		sqlUpdate = "UPDATE valsimple SET pval = REPLACE(pval, 'WSNIB', 'W') WHERE pval LIKE 'WSNIB%';"
		funval.executeQuery(conn , cur , sqlUpdate)

		conn.commit()

def validacionSimple(conn , cur , mapas , valmuni , validacion , nameBd, database):

	formato = funjson.jsonEntrada()

	resSql = funval.executeQuery(conn , cur , "SELECT COUNT(name) FROM sqlite_master WHERE type='table' AND name='tabla_{0}'".format(unicode(mapas ["cveMapa"])))

	if resSql[0][0] == 0:
		return
	
	existe = funval.existeTabla(conn , cur , "valsimple")
	if(existe == True):

		sqlInsert = "INSERT INTO  'valsimple'  ( idval  , cvepaismap , nompaismap  , cveedomap, nomedomap, cvemunmap , nommunmap ,  "
		sqlInsert +=  "distpais , distedo , distmuni , valpaismap , valedomap  , valmunmap , pval , observa , citamapa )"

		sqlInsert +=  "SELECT idval , cvepais , pais_sa ,  cveedo ,  edo_sa , cvemun , mun_sa  , " 
		sqlInsert +=  "distpais , distedo , distmuni , valpais  , valedo , valmun  , pval , observa , citamapa "

		sqlInsert +=  "FROM  'tabla_"+unicode(mapas ["cveMapa"])+"' "

		funval.executeQuery(conn , cur , sqlInsert)
		funval.executeQuery(conn , cur , formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas ["cveMapa"])))
		conn.commit()

def validados(conn , cur ,  nameBd , canvas, casoval):

	formato = funjson.jsonEntrada()

	existe = False
	segundaBD = False

	sqlTable = funval.executeQuery(conn, cur, f"SELECT COUNT(1) FROM sqlite_master WHERE type = 'table' AND name = '{nameBd}_validados' LIMIT 1")

	# Si la tabla existe, sqlTable[0][0] será 1, entonces existe = True
	if int(sqlTable[0][0]) == 1:
	    existe = True

	if existe:
	    # Si existe, borramos duplicados y insertamos
	    funval.executeQuery(conn, cur, formato["sql"][0]["deleteDupli"].replace("{#param}", "valsimple"))
	    conn.commit()

	    sqlInsert = "INSERT INTO \"" + unicode(nameBd) + "_validados\" SELECT * FROM \"valsimple\" "
	    val = funval.executeQuery(conn, cur, sqlInsert)
	else:
	    # Si no existe, creamos la tabla
	    funval.executeQuery(conn, cur, "CREATE TABLE '"+unicode(nameBd)+"_validados' AS SELECT * FROM 'valsimple'")

	funval.executeQuery(conn , cur , formato["sql"][0]["deleteDupli"].replace("{#param}" , unicode(nameBd) + "_validados" ))
	funval.executeQuery(conn , cur , formato["sql"][0]["dropTable"].replace("{#param}" , "valsimple"))
	funval.executeQuery(conn , cur , unicode(formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpe")))
	funval.executeQuery(conn , cur , unicode(formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem")))

	for layer in QgsProject.instance().mapLayers().values():
		QgsProject.instance().removeMapLayers([layer.id()])

	canvas.refresh()
	conn.commit()

def valMunicipio(conn , cur , mapas , valmuni , validacion , nameBd , radioBuffer , casoval):

	formato = funjson.jsonEntrada()

	sqlCreate = "CREATE TABLE 'tabla_"+unicode(mapas ["cveMapa"])+"' AS WITH DistanciasMinimas AS ( "

	if(valmuni["proceso"] == "paisValMarB"):
		sqlCreate += "SELECT A.idval , A.nompais, B.cvepais, B.pais_sa, B.citamapa, "
	else:

		sqlCreate += "SELECT A.idval , A.nompais,  A.nomedo ,A.nommun, B.cvepais , B.pais_sa ,  B.cveedo ,  B.edo_sa  ,  B.cvemun ,  B.mun_sa, B.citamapa,   "
	
	sqlCreate += "(ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal)))) AS distancia, "
	sqlCreate += "ROW_NUMBER() OVER (PARTITION BY A.idval ORDER BY (ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) *  cos(radians(CAST(A.latitud AS decimal)))) ASC) as row_num "
	sqlCreate += "FROM '"+unicode(valmuni["dataBase"])+"' AS A JOIN '"+unicode(mapas ["cveMapa"])+"' AS B ON "

	if(valmuni["proceso"] == "muniValB"):
		sqlCreate += "A.cvepais = B.cvepais AND A.cveedo =  B.cveedo AND A.cvemun =  B.cvemun AND "
		sqlCreate += "ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+" "

	elif(valmuni["proceso"] == "edoValB"): 
	    sqlCreate += "A.cvepais = B.cvepais AND A.cveedo =  B.cveedo AND "
	    sqlCreate += "ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+" "

	elif(valmuni["proceso"] == "paisValB"): 
	    sqlCreate += "A.cvepais = B.cvepais AND "
	    sqlCreate += "ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+" "
	
	elif(valmuni["proceso"] == "paisValMarB" ): 
		sqlCreate += "A.cvepais = B.cvepais AND "
		sqlCreate += "ST_Distance(ST_Transform(A.geom, 3857), ST_Transform(B.geom, 3857)) * cos(radians(CAST(A.latitud AS decimal))) <= "+unicode(radioBuffer)+" "

	if(valmuni["proceso"] == "paisValMarB"):
		sqlCreate += ") SELECT idval, nompais, cvepais, pais_sa, citamapa, distancia FROM DistanciasMinimas WHERE row_num = 1"
	else:
		sqlCreate += ") SELECT idval, nompais, nomedo, nommun, cvepais, pais_sa, cveedo, edo_sa, cvemun, mun_sa, citamapa, distancia FROM DistanciasMinimas WHERE row_num = 1"
	
	#print(valmuni["proceso"])
	#print(sqlCreate)
	#print("Seleccionar el municipio con la menor distancia", sqlCreate)
	resSql = funval.executeQuery(conn , cur , sqlCreate)
	funval.crearColumnas (conn , cur , mapas , valmuni , validacion , nameBd)
	conn.commit()