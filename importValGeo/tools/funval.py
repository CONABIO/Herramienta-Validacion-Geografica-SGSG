# -*- coding: utf-8 -*-
from PyQt5 import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtSql import *
from PyQt5.QtWidgets import *
from qgis.gui import *
from qgis.core import *
from qgis.utils import *
from datetime import *
from xlwt import *
from math import *
from datetime import *
from xlwt import *
from qgis.gui import QgsMessageBar
from qgis.gui import QgsMapToolEmitPoint
from PyQt5 import uic
import sqlite3 as sqlite
import os

import qgis
import time
import winsound
import funjson
import funspatial
import funclasifica
import seguimiento

def acualizaComboBox(qtCampos , posicion, nombre , idCombo , campos):

	if(campos == "camposVal"):

		formato = funjson.jsonEntrada()
		jsonBox = ["cboxId", "cboxPais", "cboxcvPais", "cboxEdo", "cboxcvEdo", "cboxMuni", "cboxcvMun", "cboxLat", "cboxLong", "cboxLoc"]
		nombre = nombre.lower()

		for i in range(10):
			qtCampos[i].addItem(unicode(nombre), unicode(idCombo))

		for i, campo_key in enumerate(jsonBox):
			if campo_key in formato:
				opciones_autoselec = [opcion.lower() for opcion in formato[campo_key][0]["autoSelec"]]

				if nombre in opciones_autoselec:
					qtCampos[i].setCurrentIndex(posicion)

def camposValida( qtCampos , jsonDatos , titulo , tipo):
	
	error = False
	formato = funjson.jsonEntrada()
	i = -1
	for json in jsonDatos:
		i += 1
		if(tipo == "selectBox"):
			if (qtCampos[i].itemData(qtCampos[i].currentIndex()) == "index"):
				mensajeTexto( formato[json][0]["msj"] , titulo)
				error = True
				break

		if(tipo == "inputBox"):
			if (len(qtCampos[i].displayText()) == 0):
				mensajeTexto( formato[json][0]["msj"] , titulo)
				error = True
				break

	return error

def cboxLlenado( qtCampos , jsonDatos , index):
    formato = funjson.jsonEntrada()

    for qt in qtCampos:
    	qt.clear()

    i = -1
    for json in jsonDatos:
    	i += 1
    	for tipos in  formato[json][0]["tipos"] :

    		if(index == 0):
    			qtCampos[i].addItem(unicode(tipos["nombre"]) , unicode(tipos["id"]))

    		elif(index == 1):
    			if(tipos["id"] == "shp"):
    				qtCampos[i].addItem("Formato shp" , unicode(tipos["id"]))
    			else:
    				qtCampos[i].addItem(unicode(tipos["nombre"]) , unicode(tipos["id"]))

def changeLyrToCoding (layer, encoding):

	layer.setProviderEncoding(unicode(encoding))
	layer.dataProvider().setEncoding(unicode(encoding))
	iface.mapCanvas().refreshAllLayers()

def cuentaDatos (conn , cur  , valmuni , mapas, nameBd, progressBarTotal): 

	logger = seguimiento.get_logger(  ruta_logs="C:/Temp/", nombre_base="validacion", nameBd=nameBd  )
	resCount1 = executeQuery(conn, cur, "SELECT COUNT(*) FROM '" + unicode(nameBd) + "' ")

	if not resCount1:
		logger.error("No se pudo obtener total de registros de " + unicode(nameBd))
		return False

	total_registros = resCount1[0][0]

	#nombre_mapa = valmuni["proceso"]
	nombre_mapa_completo = mapas["nomMapa"]

	sqlTable = existeTabla(conn, cur, "valsimple")

	if sqlTable == True:

		resCount2 = executeQuery(conn, cur, "SELECT COUNT(*) FROM 'valsimple' ")

		if resCount2 and resCount2[0][0] != 0:

			procesados = resCount2[0][0]
			porcentaje = int((procesados * 100) / total_registros) if total_registros > 0 else 0

			progressBarTotal.setValue(int(porcentaje))
			QApplication.processEvents()

			logger.info("=" * 60)
			logger.info("PROCESO DE VALIDACION ")
			logger.info("Tabla: " + unicode(nameBd))
			logger.info("Mapa: " + unicode(nombre_mapa_completo))
			#logger.info("Proceso: " + unicode(nombre_mapa))
			logger.info("Total registros: " + unicode(total_registros))
			logger.info("=" * 60)
			logger.info("Progreso: " + unicode(procesados) + "/" + unicode(total_registros) + " (" + unicode(porcentaje) + "%)")


		if resCount2 and total_registros > 0 and total_registros == resCount2[0][0]:

			progressBarTotal.setValue(100)

			logger.info("=" * 60)
			logger.info("VALIDACION COMPLETADA EXITOSAMENTE")
			logger.info("Total procesados: " + unicode(total_registros))
			logger.info("=" * 60)
			return True

	#return False

def crearColumnas(conn, cur, mapas, valmuni, validacion, nameBd):

	formato = funjson.jsonEntrada()
	nombre_tabla = "tabla_" + unicode(mapas["cveMapa"])

	consulta = unicode(formato["sql"][0]["valPragmaTable"].replace("{#param}", nombre_tabla))
	resultado = executeQuery(conn, cur, consulta)

	if not resultado:
		return

	columnas_existentes = [row[1] for row in resultado]

	columnas_necesarias = ["cvepais", "pais_sa", "cveedo", "edo_sa", "cvemun", "mun_sa","valpais", "valedo", "valmun", "observa", "distpais", "distedo","distmuni", "pval", "citamapa"]

	for columna in columnas_necesarias:
		if columna not in columnas_existentes:
			sql = "ALTER TABLE '" + nombre_tabla + "' ADD COLUMN " + unicode(columna) + " TEXT(255)"
			executeQuery(conn, cur, sql)

	conn.commit()

def dataShp (idCodif , nameTabla , valId , valPais, valcvePais , valEdo, valcveEdo , valMun , valcveMun , valLat , valLog , valLoc):

	datos = []

	for layer in QgsProject.instance().mapLayers().values():
		if(layer.name() == nameTabla):
			if(idCodif != "unicode"):

				changeLyrToCoding (layer, idCodif)

			else:

				changeLyrToCoding (layer, "System")


			if valLoc != "NA":
				request = QgsFeatureRequest().setSubsetOfAttributes([valId , valPais, valcvePais , valEdo, valcveEdo , valMun , valcveMun , valLat , valLog , valLoc], layer.fields())
			else:
				request = QgsFeatureRequest().setSubsetOfAttributes([valId , valPais, valcvePais , valEdo, valcveEdo , valMun , valcveMun , valLat , valLog ], layer.fields())

			for feature  in layer.getFeatures(request):
				idval = feature.attribute(valId)
				nompais = feature.attribute(valPais)
				cvepais = feature.attribute(valcvePais)
				nomedo = feature.attribute(valEdo)
				cveedo = feature.attribute(valcveEdo)
				nommun = feature.attribute(valMun)
				cvemun = feature.attribute(valcveMun)
				latitud = feature.attribute(valLat)
				longitud = feature.attribute(valLog)

				#print (idval, nompais,  nomedo,  nommun,  latitud, longitud)
				
				if (valLoc != "NA"):
					localidad = feature.attribute(valLoc)
					datos.append([ idval, nompais,  cvepais , nomedo, cveedo , nommun,  cvemun , latitud, longitud, localidad  ])

				if(valLoc == "NA"):
					datos.append([ idval, nompais,  cvepais , nomedo, cveedo , nommun,  cvemun ,  latitud, longitud , "" ])

			break

	if len(datos) <= 0:
		return "No existen datos en la tabla del shp: "+ unicode(nameTabla)
	else:
		return datos

def executeQuery (conn , cursor,query,params=(),commit=False):
	data=[]
	try:
		cursor.execute(query, params)

		if (cursor.description is not None):
			data = [row for row in cursor]
			conn.commit()
			return data

	except Exception as Msg:
		print (Msg,"-------->",query)
		conn.rollback()
		data = False

	return data

def existeTabla (conn , cur, tabla):

	existe = False
	
	sqlTable = executeQuery(conn , cur , f"SELECT COUNT(1) FROM sqlite_master WHERE type = 'table' AND name = '{tabla}' LIMIT 1")
	
	if int(sqlTable[0][0]) == 1:
		existe = True

	else:
		sqlCreate = "CREATE TABLE 'valsimple'  ( idval integer , " 
		sqlCreate += "'cvepaismap' TEXT(255) , 'nompaismap' TEXT(255) , 'cveedomap' TEXT(255) , 'nomedomap' TEXT(255) , "
		sqlCreate += "'cvemunmap' TEXT(255) , 'nommunmap' TEXT(255) , 'distancia' TEXT(255) ,"
		sqlCreate += "'valpaismap' TEXT(255) , 'valedomap' TEXT(255) , 'valmunmap' TEXT(255) , 'pval' TEXT(255)  , "
		sqlCreate += "'observa' TEXT(255) ,  'distpais' TEXT(255) , 'distedo' TEXT(255), 'distmuni' TEXT(255), 'citamapa' TEXT(255) )"
		executeQuery(conn , cur , sqlCreate) 
		conn.commit()

	return existe

def find_layer( myName):
	for name, layer in QgsProject.instance().mapLayers().items():
		if layer.type() == QgsMapLayer.VectorLayer and (layer.name() == myName or layer.id() == myName):
			if layer.isValid():
				layer.setProviderEncoding(u'UTF-8')
				layer.dataProvider().setEncoding(u'UTF-8')
				return layer
			else:
				return None

def fin_tiempo():

    time.sleep(3)  # Simula un proceso de 3 segundos
    #print("Proceso completado!")
    winsound.Beep(1000, 300)  # 1000 Hz por 300 ms
    time.sleep(0.2)
    winsound.Beep(1500, 300)  # 1500 Hz por 200 ms
    time.sleep(0.1)
    winsound.Beep(2000, 300)  # 2000 Hz por 100 ms
    
def isfloat(value):
    try:
        int(float(value))
        return True
    except ValueError:
        return False

def mensajeTexto(mensaje , titulo ):
	
	msgBoxTexto = QMessageBox()
	msgBoxTexto.setText(mensaje)
	msgBoxTexto.setWindowTitle(titulo)
	msgBoxTexto.exec_() 

def qtDatosTitulo( qtColumns , lenColumns , tabDato , whidth , heigth):

	tblDatos = QTableWidget(tabDato)
	tblDatos.setGeometry(QtCore.QRect(0, 0, whidth, heigth))
	tblDatos.setColumnCount(lenColumns)
	tblDatos.setSelectionMode(QAbstractItemView.MultiSelection)
	tblDatos.setHorizontalHeaderLabels(unicode(qtColumns).split(";"))
	tblDatos.setAutoScroll(True)
	tblDatos.setMaximumSize(QtCore.QSize(whidth, heigth))

	return tblDatos

def qtDatosLabel( index , numColumn , tblDatos , label):

	QLabelComenId = QtWidgets.QTableWidgetItem()
	QLabelComenId.setTextAlignment(Qt.AlignBottom | Qt.AlignLeft)
	QLabelComenId.setText(str(label))
	tblDatos.setItem(index, numColumn, QLabelComenId)

def repaceComillas(var):

	if(var not in [NULL, None]) and (len(var) != 0): #SE AGREGO UNA CONDICIÓN MÁS
		campo  = var.replace("'" , "")
		campo  = campo.replace('"', '') 
		campo = campo.translate({ord(c): "" for c in "!@#$%^&*()[]{}:<>¿?\|`~=_+"})
		return campo
	else:
		return NULL

def tiempo(tiempo_segundos):
    """Convierte segundos a formato legible con días, horas, minutos y segundos."""
    
    if tiempo_segundos < 0.001:
        milisegundos = tiempo_segundos * 1000
        return "Tiempo: {:.4f} milisegundos".format(milisegundos)
    
    elif tiempo_segundos < 1:
        milisegundos = tiempo_segundos * 1000
        return "Tiempo: {:.2f} milisegundos".format(milisegundos)
    
    elif tiempo_segundos < 60:
        return "Tiempo: {:.4f} segundos".format(tiempo_segundos)
    
    elif tiempo_segundos < 3600:
        minutos = int(tiempo_segundos // 60)
        segundos = tiempo_segundos % 60
        if segundos > 0:
            return "Tiempo: {} minutos y {:.2f} segundos".format(minutos, segundos)
        else:
            return "Tiempo: {} minutos".format(minutos)
    
    elif tiempo_segundos < 86400:  # 24 horas
        horas = int(tiempo_segundos // 3600)
        minutos = int((tiempo_segundos % 3600) // 60)
        segundos = tiempo_segundos % 60
        partes = []
        if horas > 0:
            partes.append("{} hora{}".format(horas, "s" if horas > 1 else ""))
        if minutos > 0:
            partes.append("{} minuto{}".format(minutos, "s" if minutos > 1 else ""))
        if segundos > 0:
            partes.append("{:.2f} segundo{}".format(segundos, "s" if segundos != 1 else ""))
        
        return "Tiempo: " + " y ".join(partes)
    
    else:  # Más de 1 día
        dias = int(tiempo_segundos // 86400)
        horas = int((tiempo_segundos % 86400) // 3600)
        minutos = int((tiempo_segundos % 3600) // 60)
        segundos = tiempo_segundos % 60
        
        partes = []
        if dias > 0:
            partes.append("{} día{}".format(dias, "s" if dias > 1 else ""))
        if horas > 0:
            partes.append("{} hora{}".format(horas, "s" if horas > 1 else ""))
        if minutos > 0:
            partes.append("{} minuto{}".format(minutos, "s" if minutos > 1 else ""))
        if segundos > 0:
            partes.append("{:.2f} segundo{}".format(segundos, "s" if segundos != 1 else ""))
        
        return "Tiempo: " + " y ".join(partes)

def validar_carpeta(ruta):
    
    # Verificar si existe la carpeta
    if not os.path.exists(ruta):
        try:
            os.makedirs(ruta)
        except Exception as e:
            mensajeTexto(u"Error al crear carpeta C:/Temp/: " + unicode(e), u"Error")
            return None
    
    return ruta