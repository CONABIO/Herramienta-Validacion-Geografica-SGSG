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
from PyQt5 import uic
from qgis.utils import spatialite_connect

import os
import sqlite3 as sqlite
import math
import os.path
#import imp
import sys
import psycopg2
import time
import webbrowser
import json
import itertools
import shutil, os
import re
import xlrd
import csv
import locale

ui_dlg, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'ui_importsqlite.ui'))
currentPath = os.path.dirname(__file__)

from conabio.importValGeo.tools.funjson import *
from conabio.importValGeo.tools.funval import *

class dialogSQLITE(QtWidgets.QDialog, ui_dlg):
    def __init__(self, iface , conn , cur , parent): 
        super(dialogSQLITE, self).__init__(parent)
        self.iface = iface
        self.parent = parent
        self.canvas = self.iface.mapCanvas()
        self.setupUi(self)

        self.conn = conn
        self.cur = cur

        self.progressBarValida.setValue(0)
        self.progressBarImport.setValue(0)
        self.inputNameTbl = None

        self.camposLlenado()
        self.tabWidget.setCurrentIndex(0)

        self.btnExplorar.clicked.connect(self.formatoArchivo)
        self.btnImportar.clicked.connect(self.importarInfo)
        self.btnValidar.clicked.connect(self.validarInfo)
        self.cboxTable.currentIndexChanged.connect(self.camposTabla)
        self.radioSexa = False

    def camposLlenado( self ):

        qtCampos = [self.cboxTable , self.cboxCodif , self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["dbTabla" , "codificacion" , "cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]

        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

    def camposTabla(self): 

        qtCampos = [self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]
        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

        self.idCbox = self.cboxTable.itemData(self.cboxTable.currentIndex())
        self.nameCbox = self.cboxTable.currentText()

        if (self.idCbox != None) and (self.idCbox != "index"):
            sqlColumns =  executeQuery(self.connArchivo , self.curArchivo , 'PRAGMA table_info("'+unicode(self.idCbox)+'")')
            columns = []
            for row in sqlColumns:
                columns.append(row[1])

            sorted(columns , reverse=True)
            i=0
            for nomColumns in columns:
                i += 1
                acualizaComboBox(qtCampos , i, nomColumns , nomColumns , "camposVal")

            cboxLocNA = qtCampos[6].itemData(qtCampos[6].currentIndex())
            if(cboxLocNA == "index"):
                i += 1
                qtCampos[6].addItem("No aplica" , "NA") 
                qtCampos[6].setCurrentIndex(i)
            else:
                qtCampos[6].addItem("No aplica" , "NA") 

    def formatoArchivo(self):

        browse_outfile( self , "Seleccione el archivo sqlite ","Archivos sqlite (*.sqlite)", "sqlite" , self.inputArchivo)
        pathArchivo = unicode(self.inputArchivo.displayText())

        if (pathArchivo != None) and (pathArchivo != ""):
            if(os.path.exists(pathArchivo) == True):
                self.connArchivo = sqlite.connect(pathArchivo)
                self.curArchivo = self.connArchivo.cursor()

                tblGeom = jsonEntrada()

                sqlTablas =  executeQuery(self.connArchivo , self.curArchivo , 'SELECT name FROM sqlite_master  WHERE type = "table" ')
                tablas = []

                for row in sqlTablas:
                    if(row[0] not in tblGeom["dbTabla"][0]["tablasGeom"]):
                        tablas.append(row[0])

                sorted(tablas)
                for nomTabla in tablas:
                    self.cboxTable.addItem( unicode(nomTabla) , unicode(nomTabla) ) 

    def importarInfo (self):

        formato = jsonEntrada()

        self.inputNameTbl = self.cboxTable.itemData(self.cboxTable.currentIndex()) 
        if(self.inputNameTbl == "index"):
            mensajeTexto( "Seleccione una tabla de la base de datos" , u"Error:")

        else:
            if(self.radioDecimal.isChecked()  == False) and (self.radioSexa  == False):
                mensajeTexto( "Selecciona en que tipo de coordenadas se\nencuentra la 'Latitud' y 'Longitud'" , u"Error:")
                self.tabWidget.setCurrentIndex(0)

            else:
                sql = jsonEntrada()

                existe = False
                sqlTable = executeQuery(self.conn , self.cur , "SELECT name FROM sqlite_master WHERE type='table'") 

                for row in sqlTable:
                    if( row[0] == unicode(self.inputNameTbl) ):
                        existe = True
                        break

                if (existe == True): 

                    executeQuery(self.conn , self.cur , sql["sql"][0]["deleteTable"].replace("{#param}" , self.inputNameTbl))
                    self.conn.commit()

                executeQuery(self.conn , self.cur , sql["sql"][0]["dropTable"].replace("{#param}" , self.inputNameTbl))
                executeQuery(self.conn , self.cur , sql["sql"][0]["dropTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))
                executeQuery(self.conn , self.cur , sql["sql"][0]["dropTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_validados"))
                executeQuery(self.conn , self.cur , sql["sql"][0]["deleteGeom"].replace("{#param}" , self.inputNameTbl.lower()))
                executeQuery(self.conn , self.cur , sql["sql"][0]["createTableAs"].replace("{#param}" , self.inputNameTbl))
                executeQuery(self.conn , self.cur , sql["sql"][0]["createTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))
                executeQuery(self.conn , self.cur , sql["sql"][0]["selectRecover"].replace("{#param}" , self.inputNameTbl))
                
                self.tblDatos.clearSelection()
                self.conn.commit()

                if(len(self.dataEncode) != 0):

                    convertir = False

                    if(self.radioSexa  == True):

                        msj = u"Las coordenadas en 'grados' , 'minutos' , 'segundos'\n"
                        msj += u"se va a transformar a grados decimales\n\n"
                        msj += u"¿Deseas continuar?\n"

                        continuar = mensajeTextoBoton( msj , u"Error:")

                        if(continuar == 0):
                            convertir = True
                        else:
                            convertir = None

                    if(convertir != None):
                        i = -1
                        for idval, nompais, nomedo, nommun, latitud, longitud , localidad in self.dataEncode:
                            i += 1

                            items = [novalido.upper()  for novalido in sql["noValidos"][0]["noval"]]

                            if(longitud == NULL ) or (latitud == NULL ) or (str(longitud).upper() in items) or (str(latitud).upper() in items):

                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , "
                                sqLite += "'"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ) "
                                
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = ""

                            elif (float(longitud) == 0) and (float(latitud) == 0):
                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , "
                                sqLite += "'"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ) "
                                
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = ""

                            else:
                                longi = isfloat(longitud)
                                lat = isfloat(latitud)
                                if(longi == True) and (lat == True):
                                    logFinal = unicode(longitud).strip()
                                    latFinal = unicode(latitud).strip()

                                    geom = "GeomFromText('MULTIPOINT("
                                    geom += "%f " % (float(logFinal))
                                    geom += "%f" % (float(latFinal))
                                    geom += ")', 4326)"

                                    sqLite = ""+unicode(sql["sql"][0]["insertIntoGeomData"].replace("{#param}" , self.inputNameTbl))+" VALUES "
                                    sqLite += "( "+unicode(str(i))+" , "+unicode(geom)+" ,  '"+unicode(idval)+"' ,  '"+unicode(nompais)+"' , "
                                    sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                    sqLite += "'"+unicode(localidad).strip()+"' , "
                                    sqLite += "'"+unicode(latFinal).strip()+"' ,  '"+unicode(logFinal).strip()+"' ) "
                                    executeQuery(self.conn , self.cur , sqLite)
                                    sqLite = ""
                                
                                else:

                                    sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                    sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais)+"' , "
                                    sqLite += "'"+unicode(nomedo)+"' ,  '"+unicode(nommun)+"' , "
                                    sqLite += "'"+unicode(localidad)+"' , "
                                    sqLite += "'"+unicode(latitud)+"' ,  '"+unicode(longitud)+"' ) "
     
                                    executeQuery(self.conn , self.cur , sqLite)
                                    sqLite = ""

                            val = int(( i * 100 ) / len(self.dataEncode))
                            self.progressBarImport.setValue(int(val))

                        tablas = [unicode(self.inputNameTbl) , unicode(self.inputNameTbl)+"_nulos"]
                        campos = ["idval" , "nompais" , "nomedo" , "nommun" , "nomloc" , "latitud" , "longitud"]

                        for nameTable in tablas:
                            for nameCampo in campos:
                                resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'cambianulo\' ')
                                resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'null\' OR "'+nameCampo+'" = \'NULL\'')

                        sqLite = ""+unicode(formato["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos" ))+" "
                        resSql = executeQuery(self.conn , self.cur , sqLite)

                        if(resSql[0][0] != 0): 
                            mensajeTexto("En la base '"+unicode(self.inputNameTbl) +"' \nExisten "+unicode(str(resSql[0][0]))+" registros\ncon coordenadas no validas" , "Error" )

                        self.conn.commit()
                        self.retornaDatos()
               
    def validarInfo (self):

        qtCampos = [self.cboxTable , self.cboxCodif , self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["dbTabla" , "codificacion" , "cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]
        error = camposValida(qtCampos , jsonDatos , u"Error de datos de entrada" , "selectBox")

        if(error == False):

            nameColumns = []
            self.idColumns = []

            i = -1
            for name in qtCampos:
                i += 1
                if(i > 1):
                    self.idColumns.append(qtCampos[i].itemData(qtCampos[i].currentIndex()))
                    if(qtCampos[i].currentText() == 'No aplica'):
                        nameColumns.append("Localidad")
                    else:
                        nameColumns.append(qtCampos[i].itemData(qtCampos[i].currentIndex()))

            qtColumns = ';'.join(nameColumns)
            self.tblDatos = qtDatosTitulo(qtColumns , int(len(nameColumns)) , self.tabDatos , 505 , 281)

            self.nameTabla = qtCampos[0].itemData(qtCampos[0].currentIndex())
            self.idCodif = qtCampos[1].itemData(qtCampos[1].currentIndex())

            valId = qtCampos[2].itemData(qtCampos[2].currentIndex())
            valPais = qtCampos[3].itemData(qtCampos[3].currentIndex())
            valEdo = qtCampos[4].itemData(qtCampos[4].currentIndex())
            valMun = qtCampos[5].itemData(qtCampos[5].currentIndex())
            valLat = qtCampos[6].itemData(qtCampos[6].currentIndex())
            valLog = qtCampos[7].itemData(qtCampos[7].currentIndex())
            valLoc = qtCampos[8].itemData(qtCampos[8].currentIndex())

            self.datos = dataSqlite (self.connArchivo , self.curArchivo , self.nameTabla , valId , valPais, valEdo, valMun , valLat , valLog , valLoc)
            if type(self.datos) != list:
                mensajeTexto( self.datos , u"Error de consulta")
            else:

                self.iface.messageBar().pushMessage( u"Cargando información de : "+ unicode(self.nameTabla) , Qgis.Success, 25) 

                rows = -1
                erroresCoficicacion = []
                self.dataEncode = []

                for index in range( len(self.datos)):
                    rows += 1

                    if(rows <= 1000) or (rows == len(self.datos)):
                        self.tblDatos.insertRow(rows)

                    i=-1
                    valuesEncode = []

                    for nomcolum in self.datos[index]:

                        i += 1

                        if(self.idCodif != "unicode"):
                            columnCodif = qtDatosCodif(nomcolum, self.idCodif)

                            if(columnCodif[0]  == True):

                                if(rows <= 1000) or (rows == len(self.datos)):
                                    if type(nomcolum) == int or type(nomcolum) == float:
                                        qtDatosLabel( rows , i , self.tblDatos , nomcolum)
                                    else:
                                        qtDatosLabel( rows , i , self.tblDatos , columnCodif[1])

                                if type(nomcolum) == int or type(nomcolum) == float:
                                    valuesEncode.append(nomcolum)
                                else:
                                    if(nomcolum == NULL or nomcolum == "NULL"):
                                        valuesEncode.append('cambianulo')
                                    else:
                                        valuesEncode.append( columnCodif[1] )

                            else:
                                erroresCoficicacion.append(columnCodif[1] + nomcolum + "\n")
                                error = True
                        else:

                            if(rows <= 1000) or (rows == len(self.datos)):

                                if type(nomcolum) == int or type(nomcolum) == float:
                                    qtDatosLabel( rows , i , self.tblDatos , nomcolum)
                                else:
                                    qtDatosLabel( rows , i , self.tblDatos , repaceComillas(unicode(nomcolum)))

                            if type(nomcolum) == int or type(nomcolum) == float:
                                valuesEncode.append(nomcolum)
                            else:
                                if(nomcolum == NULL or nomcolum == "NULL"):
                                    valuesEncode.append('cambianulo')
                                else:
                                    valuesEncode.append(repaceComillas(unicode(nomcolum)))

                    self.dataEncode.append(valuesEncode)

                    if(rows != 0):
                        val = int(( rows * 100 ) / len(self.datos) )
                        self.progressBarValida.setValue(int(val))

                if len (erroresCoficicacion) >= 1:
                    mensajeTexto( erroresCoficicacion , u"Error de codificación")

                self.tabWidget.setCurrentIndex(1)
                self.progressBarValida.setValue(100)
                self.conn.commit()

    def retornaDatos(self):

        sql = jsonEntrada()
        resCount = executeQuery(self.conn , self.cur , sql["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl)))
        self.done(1)

        if(self.inputNameTbl != None) and (resCount[0][0]  != 0):
            return (self.inputNameTbl , len(self.dataEncode))

        if(self.inputNameTbl == None) or (resCount[0][0]  == 0):
            return (self.inputNameTbl , 0)