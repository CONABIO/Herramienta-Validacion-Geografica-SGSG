# # -*- coding: utf-8 -*-
import funjson
import funval
import funspatial

def georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , radioBuffer , progressBarTotal, valPosicion):

	formato = funjson.jsonEntrada()

	total = funval.cuentaDatos (conn , cur , valmuni , mapas, nameBd, progressBarTotal)
	if(total == None):

		funval.executeQuery(conn , cur , unicode(formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas["cveMapa"]))))
		#print("L 50 " ,formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas["cveMapa"])))

		#if(valmuni["proceso"]  == "paisValMar"):
		#print(f"Linea 53 cuentaDatos: {total} del proceso {valmuni['proceso']} con el mapa {mapas ['cveMapa']} del caso {casoval}")
		#print(valmuni["proceso"], mapas ["cveMapa"], proceso)

		insert = funspatial.insertDataGeom(database , conn , cur , mapas , valmuni , validacion , nameBd , radioBuffer , valmuni["espacial"] , casoval)
		#print("El retorno de insertDataGeom es: ", insert)
		if(insert == True):

			if(valmuni["proceso"]  == "paisValMar"):
				if (mapas["cveMapa"] == "zeegw2024" and casoval != "Caso 4"):
					sqlDetele = 'DELETE FROM "tabla_'+unicode(mapas ["cveMapa"])+'" WHERE idval IN (SELECT idval FROM "'+valmuni["dataBase"]+'" as A JOIN   "islaCozumelMujeres" AS B ON  ST_Contains(B.geom , A.geom)= 1)'
					funval.executeQuery(conn , cur , sqlDetele)
					conn.commit()

			funspatial.actualizaPval(conn , cur , mapas , valmuni , validacion , nameBd , pathDir , casoval)
			funspatial.calculaDistEdoPais(conn , cur , mapas , valmuni , validacion , nameBd  , pathDir , casoval , radioBuffer, valPosicion)
			funspatial.calMenorDist(conn , cur , mapas , valmuni , validacion , nameBd  , pathDir , casoval , radioBuffer, valPosicion)
			funval.executeQuery(conn , cur , formato["sql"][0]["deleteDupli"].replace("{#param}" , "tabla_"+unicode(mapas ["cveMapa"])))

			if (mapas ["cveMapa"] == "muni_1995ig"):
				funval.executeQuery(conn , cur , "UPDATE \"tabla_"+unicode(mapas ["cveMapa"])+"\" SET pval =  pval || 'ig' ") 

			funspatial.validacionSimple(conn , cur , mapas , valmuni , validacion , nameBd, database)
		
		funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , valmuni["dataBase"]))
		funval.executeQuery(conn , cur , formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas ["cveMapa"])))
		conn.commit()

def georrefValiCaso4(conn , cur , mapas,database, nameBd, radioBuffer, progressBarTotal):

	formato = funjson.jsonEntrada()

	total = funval.cuentaDatos (conn , cur , "" , mapas, nameBd, progressBarTotal)
	#print(total)
	if(total == None):

		# Eliminamos la tabla si existe en la base de datos
		funval.executeQuery(conn , cur , unicode(formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas["cveMapa"]))))
		# Insertamos todos los registros a validacionpem
		insert = funspatial.insertDataGeomCaso4(database , conn , cur , mapas   , nameBd , radioBuffer)
		if(insert == True):

			funval.executeQuery(conn , cur , formato["sql"][0]["deleteDupli"].replace("{#param}" , "tabla_"+unicode(mapas ["cveMapa"])))
			funspatial.validacionSimple(conn , cur , mapas , "" , "" , nameBd, database)

		funval.executeQuery(conn , cur , formato["sql"][0]["deleteTable"].replace("{#param}" , "validacionpem"))
		funval.executeQuery(conn , cur , formato["sql"][0]["valDropTable"].replace("{#param}" , unicode(mapas ["cveMapa"])))
		conn.commit()


def validacionPEM (conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	###Proceso paisValMar con los mapas del apartado de marinos 
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMar"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso con los mapas del apartado de terrestres y la validación del tercer nivel (muniVal , muniValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["segundoNivel"]:
			if(mapas["selec"] == True):	
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)


	#Proceso con los mapas del apartado de terrestres y la validación del tercer nivel (edoVal , edoValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["tercerNivel"]:
			if(mapas["selec"] == True):	
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso con los mapas del apartado de terrestres y la validación del cuarto nivel (paisVal , paisValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["cuartoNivel"]:	
			if(mapas["selec"] == True):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso paisValMar con los mapas del apartado de marinos que se encuentran en la ZEE 2km
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMarB"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)


	# Proceso en el cual existen datos que son de otros paises y son no validos
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["septimoNivel"]:
			if (valmuni["proceso"] == "faltantes"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)
		break

	#Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintoNivel)
	# Si la vadicaxión es para MEXICO intersectar con SFyCA y vzeesf1gw_3 y
	# Si la validación es para SFyCA intersectar con el mapa más actual para MEXICO zeegw2024

	if(validacion == 'Mexico'):
		valPosicionNoVal1 = 1

	elif(validacion == 'SFyCA'):
		valPosicionNoVal1 = 0
	
	valPosicionNoVal2 = 2

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoVal"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["marino"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoValMar"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break


	# Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintNivel)
	# Si la vadicaxión es para MEXICO o  SFyCA intersectar con Otros Paises y zee_mundial y

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["marino"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValMarW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

def validacionPE (conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	###Proceso paisValMar con los mapas del apartado de marinos 
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMar"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso con los mapas del apartado de terrestres y la validación del tercer nivel (edoVal , edoValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["tercerNivel"]:
			if(mapas["selec"] == True):	
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso con los mapas del apartado de terrestres y la validación del cuarto nivel (paisVal , paisValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["cuartoNivel"]:	
			if(mapas["selec"] == True):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso paisValMar con los mapas del apartado de marinos que se encuentran en la ZEE 2km
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMarB"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	# Proceso en el cual existen datos que son de otros paises y son no validos
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["septimoNivel"]:
			if (valmuni["proceso"] == "faltantes"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)
		break

	#Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintoNivel)
	# Si la vadicaxión es para MEXICO intersectar con SFyCA y vzeesf1gw_3 y
	# Si la validación es para SFyCA intersectar con el mapa más actual para MEXICO zeegw2024

	if(validacion == 'Mexico'):
		valPosicionNoVal1 = 1

	elif(validacion == 'SFyCA'):
		valPosicionNoVal1 = 0
	
	valPosicionNoVal2 = 2

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoVal"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["marino"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoValMar"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break

	# Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintNivel)
	# Si la vadicaxión es para MEXICO intersectar con SFyCA y vzeesf1gw_3 y
	# Si la validación es para SFyCA intersectar con el mapa más actual para MEXICO zeegw2024

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["marino"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValMarW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

def validacionP (conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	###Proceso paisValMar con los mapas del apartado de marinos 
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMar"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso con los mapas del apartado de terrestres y la validación del cuarto nivel (paisVal , paisValB)
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["cuartoNivel"]:	
			if(mapas["selec"] == True):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	#Proceso paisValMar con los mapas del apartado de marinos que se encuentran en la ZEE 2km
	for valmuni in formato["procesoVal"][0]["primerNivel"]:
		if (valmuni["proceso"] == "paisValMarB"):
			for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["marino"]:
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)

	# Proceso en el cual existen datos que son de otros paises y son no validos
	for mapas in  formato["valdiv"][0]["tipos"][valPosicion]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["septimoNivel"]:
			if (valmuni["proceso"] == "faltantes"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicion)
		break

	#Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintoNivel)
	# Si la vadicaxión es para MEXICO intersectar con SFyCA y vzeesf1gw_3 y
	# Si la validación es para SFyCA intersectar con el mapa más actual para MEXICO zeegw2024

	if(validacion == 'Mexico'):
		valPosicionNoVal1 = 1

	elif(validacion == 'SFyCA'):
		valPosicionNoVal1 = 0
	
	valPosicionNoVal2 = 2

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoVal"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal1]["marino"]: 
		for valmuni in formato["procesoVal"][0]["quintoNivel"]:
			if (valmuni["proceso"] == "paisNoValMar"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal1)
		break

	# Proceso con los mapas del apartado de terrestres y Marinos de la validación(quintNivel)
	# Si la vadicaxión es para MEXICO intersectar con SFyCA y vzeesf1gw_3 y
	# Si la validación es para SFyCA intersectar con el mapa más actual para MEXICO zeegw2024

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["terrestre"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

	for mapas in  formato["valdiv"][0]["tipos"][valPosicionNoVal2]["marino"]: 
		for valmuni in formato["procesoVal"][0]["sextoNivel"]:
			if (valmuni["proceso"] == "paisNoValMarW"):
				georrefValidacion(conn , cur , mapas , valmuni , database , nameBd , pathDir , casoval , mapasActivos , validacion , distBuffer , progressBarTotal, valPosicionNoVal2)
		break

def validacionPEMNulos (conn , cur , database , nameBd , pathDir , casoval , mapasActivos , validacion , formato , distBuffer , progressBarTotal , valPosicion):

	# Secuencia de validación de acuerdo al seguimiento que dijo Alejandra para los registros que no tienen País, Estado y Municipio

	# 1.- Se toma el municipio mas actual de México, en este caso muni_2024mx
	for mapas in  formato["valdiv"][0]["tipos"][0]["terrestre"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break

	# 2.- Zona Enonómica Exclusiva de México, en este caso zeegw2024
	for mapas in  formato["valdiv"][0]["tipos"][0]["marino"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break

	# 3.- SNIB Sin Fronteras y Centroamérica, en este caso sfyca
	for mapas in  formato["valdiv"][0]["tipos"][1]["terrestre"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break

	# 4.- Zona Enonómica Exclusiva de México SNIB Sin Fronteras y Centroamérica, en este caso vzeesf1gw_3ca
	for mapas in  formato["valdiv"][0]["tipos"][1]["marino"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break

	# 5.- Paises del Mundo, en este caso gadm36_1_EdoMun
	for mapas in  formato["valdiv"][0]["tipos"][2]["terrestre"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break

	# 5.- Zona Enonómica Exclusiva del Mundo, en este caso zee_mundial
	for mapas in  formato["valdiv"][0]["tipos"][2]["marino"]: 
		#print(mapas["cveMapa"] , mapas["nomMapa"])
		georrefValiCaso4(conn , cur , mapas,database, nameBd, distBuffer, progressBarTotal)
		break


