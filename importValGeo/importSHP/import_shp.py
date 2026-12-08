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

ui_dlg, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'ui_importshp.ui'))
currentPath = os.path.dirname(__file__)

from conabio.importValGeo.tools.funjson import *
from conabio.importValGeo.tools.funval import *

class dialogSHP(QtWidgets.QDialog, ui_dlg):
    def __init__(self, iface , conn , cur , parent): 
        super(dialogSHP, self).__init__(parent)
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
        self.formatoSHP()
        self.tabWidget.setCurrentIndex(0)

        self.btnImportar.clicked.connect(self.importarInfo)
        self.btnValidar.clicked.connect(self.validarInfo)
        self.cboxShp.currentIndexChanged.connect(self.camposTabla)
        self.radioDecimal = True
        self.nameTabla = None

    def camposLlenado( self ):

        
        
        qtCampos = [self.cboxShp , self.cboxCodif , self.cboxId , self.cboxPais , self.cboxcvPais , self.cboxEdo , self.cboxcvEdo , self.cboxMuni , self.cboxcvMun, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["shp" , "codificacion" , "cboxId" , "cboxPais" , "cboxcvPais" , "cboxEdo" , "cboxcvEdo" ,"cboxMuni" , "cboxcvMun" , "cboxLat" , "cboxLong" , "cboxLoc"]

        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

        self.cboxCasoVal.addItem(u"Seleccione un caso de validación" , "index")
        

    def camposTabla(self):

        formato = jsonEntrada()

        qtCampos = [self.cboxId , self.cboxPais , self.cboxcvPais , self.cboxEdo , self.cboxcvEdo , self.cboxMuni , self.cboxcvMun, self.cboxLat , self.cboxLong , self.cboxLoc ]
        jsonDatos = ["cboxId" , "cboxPais" , "cboxcvPais" , "cboxEdo" , "cboxcvEdo" ,"cboxMuni" , "cboxcvMun" , "cboxLat" , "cboxLong" , "cboxLoc"]
        cboxLlenado(qtCampos , jsonDatos ,  self.tabWidget.currentIndex())

        self.nameTabla = self.cboxShp.itemData(self.cboxShp.currentIndex())
        self.nameCbox = self.cboxShp.currentText()

        if (self.nameTabla != None) and (self.nameTabla != "index"):
            vLayerA = find_layer(self.nameTabla)
            if(vLayerA != None):

                i=0
                for field in vLayerA.fields():
                    i +=1
                    acualizaComboBox(qtCampos , i, field.name() , field.name() , "camposVal")

                cboxLocNA = qtCampos[9].itemData(qtCampos[9].currentIndex())
                if(cboxLocNA == "index"):
                    i += 1
                    qtCampos[9].addItem("No aplica" , "NA") 
                    qtCampos[9].setCurrentIndex(i)
                else:
                    qtCampos[9].addItem("No aplica" , "NA") 

                i=0
                for proceso in formato["valdiv"][0]["casoval"]:
                    self.cboxCasoVal.addItem(proceso , i)
                    i += i

                self.cboxCasoVal.addItem("No aplica", i+1)

                qtCampos[2].addItem("No aplica" , "NA") 
                qtCampos[4].addItem("No aplica" , "NA") 
                qtCampos[6].addItem("No aplica" , "NA") 

    def formatoSHP(self):

        for name, layer in QgsProject.instance().mapLayers().items():
            self.cboxShp.addItem(layer.name() , layer.name() )

        iface.mapCanvas().refresh()

    def importarInfo (self):

        formato = jsonEntrada()

        self.inputNameTbl = self.cboxShp.itemData(self.cboxShp.currentIndex()) 
        if(self.inputNameTbl == "index"):
            mensajeTexto( "Seleccione un shapefile" , u"Error:")

        else:
            if (self.radioDecimal  == True):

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

                data = []

                if(len(self.dataEncode) != 0):

                    i = -1

                    

                    if(self.cboxCasoVal.currentText() != "No aplica"):
                        casoVal = "'"+unicode(self.cboxCasoVal.currentText()).strip()+"'"
                    elif(self.cboxCasoVal.currentText() == "No aplica"):
                        casoVal = NULL


                    for idval, nompais, cvepais, nomedo, cveedo , nommun, cvemun, latitud, longitud , localidad in self.dataEncode:
                        i += 1

                        items = [novalido.upper()  for novalido in sql["noValidos"][0]["noval"]]

                        if(longitud == NULL ) or (latitud == NULL ) or (str(longitud).upper() in items) or (str(latitud).upper() in items):

                            sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                            sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' ,  '"+unicode(cvepais).strip()+"' , "
                            sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(cveedo).strip()+"' ,  '"+unicode(nommun).strip()+"' ,  '"+unicode(cvemun).strip()+"', "
                            sqLite += "'"+unicode(localidad).strip()+"' , '"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ,  "+unicode(casoVal).strip()+" ) "
                            executeQuery(self.conn , self.cur , sqLite)
                            sqLite = ""

                        elif (float(longitud) == 0) and (float(latitud) == 0):
                            sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                            sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' ,  '"+unicode(cvepais).strip()+"' , "
                            sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(cveedo).strip()+"' ,  '"+unicode(nommun).strip()+"' ,  '"+unicode(cvemun).strip()+"' , "
                            sqLite += "'"+unicode(localidad).strip()+"' , '"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ,  "+unicode(casoVal).strip()+" ) "
                            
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

                                if (self.safe_upper(nompais) in items):
                                    nompais = "NULL"
                                else:
                                    nompais = "'"+unicode(nompais).strip()+"'"

                                if (self.safe_upper(nomedo) in items):
                                    nomedo = "NULL"
                                else:
                                    nomedo = "'"+unicode(nomedo).strip()+"'"

                                if (self.safe_upper(nommun) in items):
                                    nommun = "NULL"
                                else:
                                    nommun = "'"+unicode(nommun).strip()+"'"

                                sqLite = ""+unicode(sql["sql"][0]["insertIntoGeomData"].replace("{#param}" , self.inputNameTbl))+" VALUES "
                                sqLite += "( "+unicode(str(i))+" , "+unicode(geom)+" , '"+unicode(idval)+"' ,  "+unicode(nompais).strip()+" ,  '"+unicode(cvepais).strip()+"' , "
                                sqLite += ""+unicode(nomedo).strip()+" ,  '"+unicode(cveedo).strip()+"' ,  "+unicode(nommun).strip()+" ,  '"+unicode(cvemun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , '"+unicode(latFinal).strip()+"' ,  '"+unicode(logFinal).strip()+"' ,  "+unicode(casoVal).strip()+"  ) "
                                #print(sqLite)
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = ""

                            else:
                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' ,  '"+unicode(cvepais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(cveedo).strip()+"' ,  '"+unicode(nommun).strip()+"' ,  '"+unicode(cvemun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , '"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ,  "+unicode(casoVal).strip()+"  ) "
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = ""

                        val = int(( i * 100 ) / len(self.dataEncode))
                        self.progressBarImport.setValue(int(val))

                    tablas = [unicode(self.inputNameTbl) , unicode(self.inputNameTbl)+"_nulos"]
                    campos = ["idval" , "nompais" , "cvepais", "nomedo" , "cveedo", "nommun" , "cvemun" ,"nomloc" , "latitud" , "longitud"]

                    for nameTable in tablas:
                        for nameCampo in campos:
                            resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'cambianulo\' ')
                            resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'null\' OR "'+nameCampo+'" = \'NULL\' OR "'+nameCampo+'" = ""')

                    sqLite = ""+unicode(formato["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos" ))+" "
                    resSql = executeQuery(self.conn , self.cur , sqLite)

                    if(resSql[0][0] != 0): 
                        mensajeTexto("En la base '"+unicode(self.inputNameTbl) +"' \nExisten "+unicode(str(resSql[0][0]))+" registros\ncon coordenadas no validas" , "Error" )

                    self.conn.commit()
                    self.retornaDatos()

    def safe_upper(self, val):
        try:
            return unicode(val).strip().upper()
        except:
            return ""

    def validarInfo (self):

        qtCampos = [self.cboxShp , self.cboxCodif , self.cboxId , self.cboxPais , self.cboxcvPais , self.cboxEdo , self.cboxcvEdo , self.cboxMuni , self.cboxcvMun, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["shp" , "codificacion" , "cboxId" , "cboxPais" , "cboxcvPais" , "cboxEdo" , "cboxcvEdo" ,"cboxMuni" , "cboxcvMun" , "cboxLat" , "cboxLong" , "cboxLoc"]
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
            self.tblDatos = qtDatosTitulo(qtColumns , int(len(nameColumns)) , self.tabDatos , 700 , 280)

            self.nameTabla = qtCampos[0].itemData(qtCampos[0].currentIndex())
            self.idCodif = qtCampos[1].itemData(qtCampos[1].currentIndex())

            valId       = qtCampos[2].itemData(qtCampos[2].currentIndex())
            valPais     = qtCampos[3].itemData(qtCampos[3].currentIndex())
            valcvePais  = qtCampos[4].itemData(qtCampos[4].currentIndex())
            valEdo      = qtCampos[5].itemData(qtCampos[5].currentIndex())
            valcveEdo   = qtCampos[6].itemData(qtCampos[6].currentIndex())
            valMun      = qtCampos[7].itemData(qtCampos[7].currentIndex())
            valcveMun   = qtCampos[8].itemData(qtCampos[8].currentIndex())
            valLat      = qtCampos[9].itemData(qtCampos[9].currentIndex())
            valLog      = qtCampos[10].itemData(qtCampos[10].currentIndex())
            valLoc      = qtCampos[11].itemData(qtCampos[11].currentIndex())
            

            self.datos = dataShp (self.idCodif , self.nameTabla , valId , valPais, valcvePais , valEdo, valcveEdo , valMun , valcveMun , valLat , valLog , valLoc)

            if type(self.datos) != list:
                mensajeTexto( datos , u"Error de consulta")
            else:
                self.iface.messageBar().pushMessage( u"Cargando información de : "+ unicode(self.nameTabla) , Qgis.Success, 25) 

                rows = -1
                erroresCoficicacion = []
                self.dataEncode = []

                for index in range( len(self.datos)):
                    error = False
                    rows += 1

                    if(rows <= 1000) or (rows == len(self.datos)):
                        self.tblDatos.insertRow(rows)

                    i=-1
                    valuesEncode = []

                    for nomcolum in self.datos[index]:
                        i += 1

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
                        val = int(( rows * 100 ) / len(self.datos))
                        self.progressBarValida.setValue(int(val))

                if len (erroresCoficicacion) >= 1:
                    mensajeTexto(''.join(erroresCoficicacion) , u"Error de codificación")

                self.tabWidget.setCurrentIndex(1)
                self.progressBarValida.setValue(100)
                self.conn.commit()

    def retornaDatos(self):

        sql = jsonEntrada()
        resCount = executeQuery(self.conn , self.cur , sql["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl)))
        self.done(1)

        if(self.inputNameTbl != None) and (resCount[0][0]  != 0):
            return (self.inputNameTbl , len(self.dataEncode) , self.cboxCasoVal.currentText())

        if(self.inputNameTbl == None) or (resCount[0][0]  == 0):
            return (self.inputNameTbl , 0 , self.cboxCasoVal.currentText())