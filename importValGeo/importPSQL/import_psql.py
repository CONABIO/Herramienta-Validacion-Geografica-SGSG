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

ui_dlg, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'ui_importpsql.ui'))
currentPath = os.path.dirname(__file__)

from conabio.importValGeo.tools.funjson import *
from conabio.importValGeo.tools.funval import *

class dialogPSQL(QtWidgets.QDialog, ui_dlg):
    def __init__(self, iface , conn , cur , option, parent): 
        super(dialogPSQL, self).__init__(parent)
        self.iface = iface
        self.parent = parent
        self.canvas = self.iface.mapCanvas()
        self.setupUi(self)

        self.conn = conn
        self.cur = cur

        self.progressBarValida.setValue(0)
        self.progressBarImport.setValue(0)
        self.inputNameTbl = None
        self.operacion = None

        self.camposLlenado()
        #self.conexionPostgres()
        self.tabWidget.setCurrentIndex(0)

        self.btnImportar.clicked.connect(self.importarInfo)
        self.btnPostgres.clicked.connect(self.conexionPostgres)
        self.btnValidar.clicked.connect(self.validarInfo)
        self.cboxTable.currentIndexChanged.connect(self.camposTabla)
        self.radioSexa = False

        if (option == "exportar"):
            self.operacion = True
            self.resize(545,90)
            self.setMaximumSize(545,90)

        elif (option == None):
            self.operacion = False
            self.resize(545,453)
        
    def camposLlenado( self ):

        qtCampos = [self.cboxTable , self.cboxCodif , self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["dbTabla" , "codificacion" , "cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]

        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

    def camposTabla(self): 

        qtCampos = [self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
        jsonDatos = ["cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]
        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

        self.nameTabla = self.cboxTable.itemData(self.cboxTable.currentIndex())
        self.nameCbox = self.cboxTable.currentText()

        if (self.nameTabla != None) and (self.nameTabla != "index"):
            columns = tablasPostgres (self.db , "nomColumns" , self.nameTabla)
            sorted(columns , reverse=True)
            if type(columns) != list:

                QMessageBox.critical(self, "Error", unicode(columns))
            else:

                i = 0
                for nomColumns in columns:
                    i += 1
                    acualizaComboBox(qtCampos , i, nomColumns[0] , nomColumns[0] , "camposVal")

                cboxLocNA = qtCampos[6].itemData(qtCampos[6].currentIndex())
                if(cboxLocNA == "index"):
                    i += 1
                    qtCampos[6].addItem("No aplica" , "NA") 
                    qtCampos[6].setCurrentIndex(i)
                else:
                    qtCampos[6].addItem("No aplica" , "NA") 

    def conexionPostgres(self): 
        campos = validaCampos(self.inputServ.displayText(), self.inputBase.displayText(), self.inputUser.displayText(), self.inputPwd.text(), self.inputPuerto.text())
        if campos != None:
            QMessageBox.critical(self, 'Mensaje de error', campos)
        else:
            self.db = conexion(self.inputServ.displayText(), self.inputBase.displayText(), self.inputUser.displayText(), self.inputPwd.text(), int(self.inputPuerto.text()))
            if(self.db != False):

                self.iface.messageBar().pushMessage( u"La conexión al servidor tuvo éxito" , Qgis.Success, 5)

                if (self.operacion == True):
                    self.retornaDatos()

                else:

                    tablas = tablasPostgres (self.db , "nomTablas" , self.inputBase.displayText())
                    sorted(tablas)
                    if type(tablas) != list:
                        QMessageBox.critical(self, "Error", unicode(tablas))
                    else:
                        self.cboxTable.clear()
                        for nomTabla in tablas:
                            self.cboxTable.addItem( unicode(nomTabla[0]) , unicode(nomTabla[0]) ) 
            else:
                QMessageBox.information(self, "Registro de conexión", u"Seleccione una base de datos local")

    def importarInfo (self):

        formato = jsonEntrada()

        self.inputNameTbl = self.cboxTable.itemData(self.cboxTable.currentIndex()) 
        self.progressBarImport.setValue(0)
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

                data = []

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

                        items = [NULL, 'cambianulo', None, '-']
                        for noval in formato["noValidos"][0]["noval"]:
                            items.extend([noval, noval.upper()])

                        i = -1

                        while len(self.dataEncode) > 0:
                            i += 1
                            idval = self.dataEncode[0][0]
                            nompais = self.dataEncode[0][1]
                            nomedo = self.dataEncode[0][2]
                            nommun = self.dataEncode[0][3]
                            latitud = self.dataEncode[0][4]
                            longitud = self.dataEncode[0][5]
                            localidad = self.dataEncode[0][6]

                            if (longitud in items or latitud in items) or ((float(longitud) == 0) and (float(latitud) == 0)):

                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , "
                                sqLite += "'"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ) "
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = None

                            else:
                                if(convertir == True):
                                    longi = isfloat(decimal (longitud))
                                    lat = isfloat(decimal (latitud))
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
                                    sqLite = None

                                else:
                                    sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                    sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais)+"' , "
                                    sqLite += "'"+unicode(nomedo)+"' ,  '"+unicode(nommun)+"' , "
                                    sqLite += "'"+unicode(localidad)+"' , "
                                    sqLite += "'"+unicode(latitud)+"' ,  '"+unicode(longitud)+"' ) "
                                    executeQuery(self.conn , self.cur , sqLite)
                                    sqLite = None

                            val = int(( i * 100 ) / (i + len(self.dataEncode))) #i + len(self.dataEncode) == Total
                            self.progressBarImport.setValue(int(val))
                            self.dataEncode.pop(0)

                        self.dataEncode = i + 1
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

        start = time.time()

        self.progressBarValida.setValue(0)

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
            self.tblDatos = qtDatosTitulo(qtColumns , int(len(nameColumns)) , self.tabDatos , 505 , 280)

            self.nameTabla = qtCampos[0].itemData(qtCampos[0].currentIndex())
            self.idCodif = qtCampos[1].itemData(qtCampos[1].currentIndex())

            valId = qtCampos[2].itemData(qtCampos[2].currentIndex())
            valPais = qtCampos[3].itemData(qtCampos[3].currentIndex())
            valEdo = qtCampos[4].itemData(qtCampos[4].currentIndex())
            valMun = qtCampos[5].itemData(qtCampos[5].currentIndex())
            valLat = qtCampos[6].itemData(qtCampos[6].currentIndex())
            valLog = qtCampos[7].itemData(qtCampos[7].currentIndex())
            valLoc = qtCampos[8].itemData(qtCampos[8].currentIndex())

            self.dataEncode = dataPostgres (self.db , self.nameTabla , valId , valPais, valEdo, valMun , valLat , valLog , valLoc)
            if type(self.dataEncode) != list:
                mensajeTexto(self.dataEncode, u"Error de consulta")
            
            else:
                self.iface.messageBar().pushMessage( u"Cargando información de : "+ unicode(self.nameTabla) , Qgis.Success, 25) 

                erroresCoficicacion = []

                for i in range(len(self.dataEncode)):
                    if i + 1 <= 1000:
                        self.tblDatos.setRowCount(i + 1)

                    j = 0 #Columnas

                    for atr in self.dataEncode[i]:
                        if atr == NULL or atr == "NULL" or atr == None or atr == "None":
                            if i + 1 <= 1000:
                                qtDatosLabel(i, j , self.tblDatos , atr) 

                            self.dataEncode[i][j] = 'cambianulo'
                        else:
                            if (self.idCodif != "unicode"):
                                valido, atr = qtDatosCodif(atr, self.idCodif)

                                if (valido == True):
                                    self.dataEncode[i][j] = atr

                                else:
                                    erroresCoficicacion.append("Linea " + str(i + 1) + " " + atr + "\n")
                                    error = True

                            else:
                                intentaDouble = True

                                if type(atr) == int or type(atr) == float:
                                    intentaDouble = False

                                if intentaDouble == True and type(atr) == str and atr.isnumeric() == True:
                                    self.dataEncode[i][j] = int(float(atr))
                                    intentaDouble = False

                                if intentaDouble == True:
                                    try:
                                        if atr.find(".") != -1:
                                            atr = float(atr)
                                        else:
                                            atr = int(atr)
                                    except:
                                        intentaDouble = False

                                    if intentaDouble == False:
                                        atr = repaceComillas(unicode(atr))

                                    self.dataEncode[i][j] = atr

                            if i + 1 <= 1000:
                                #print (i - 1, j , self.tblDatos , self.datos[0][j])
                                qtDatosLabel(i, j , self.tblDatos , self.dataEncode[i][j]) 

                        j += 1

                    val = int(( i * 100 ) / (len(self.dataEncode))) #Progreso
                    self.progressBarValida.setValue(int(val)) #Progreso


            # self.datos = dataPostgres (self.db , self.nameTabla , valId , valPais, valEdo, valMun , valLat , valLog , valLoc)
            # if type(self.datos) != list:
            #     mensajeTexto( self.datos , u"Error de consulta")
            
            # else:
            #     self.iface.messageBar().pushMessage( u"Cargando información de : "+ unicode(self.nameTabla) , Qgis.Success, 25) 

                # erroresCoficicacion = []
                # self.dataEncode = []

                # i = 0 #Filas

                # while len(self.datos) > 0:
                #     i += 1

                #     if i <= 1000:
                #         self.tblDatos.setRowCount(i)
                #         #self.tblDatos.insertRow(i)

                #     j = 0 #Columnas

                #     for atr in self.datos[0]:
                #         if atr == NULL or atr == "NULL" or atr == None or atr == "None":
                #             if i <= 1000:
                #                 qtDatosLabel(i - 1, j , self.tblDatos , atr) 

                #             self.datos[0][j] = 'cambianulo'
                #         else:
                #             if (self.idCodif != "unicode"):
                #                 valido, atr = qtDatosCodif(atr, self.idCodif)

                #                 if (valido == True):
                #                     self.datos[0][j] = atr

                #                 else:
                #                     erroresCoficicacion.append("Linea " + str(i - 1) + " " + atr + "\n")
                #                     error = True

                #             else:
                #                 intentaDouble = True

                #                 if type(atr) == int or type(atr) == int:
                #                     intentaDouble = False

                #                 if atr.isdigit() == True and intentaDouble == True:
                #                     self.datos[0][j] = int(atr)
                #                     intentaDouble = False

                #                 if intentaDouble == True:
                #                     try:
                #                         atr = float(atr)
                #                     except:
                #                         intentaDouble = False

                #                     if intentaDouble == False:
                #                         atr = repaceComillas(unicode(atr))

                #                     self.datos[0][j] = atr

                #             if i <= 1000:
                #                 #print (i - 1, j , self.tblDatos , self.datos[0][j])
                #                 qtDatosLabel(i - 1, j , self.tblDatos , self.datos[0][j]) 

                #         j += 1

                #     self.dataEncode.append(self.datos[0]) #Agregar nuevos valores codificados a la lista
                #     self.datos.pop(0) #Ir vaciando lista original
                #     val = int(( i * 100 ) / (i + len(self.datos)) ) #Progreso i + len(self.datos) == Total
                #     self.progressBarValida.setValue(int(val)) #Progreso

                ###################################################

                if len (erroresCoficicacion) > 0:
                    mensajeTexto( erroresCoficicacion , u"Error de codificación")

                self.tabWidget.setCurrentIndex(1)
                self.progressBarValida.setValue(100)
                self.conn.commit()

                end = time.time()

                print (end - start)
                # print (len(self.dataEncode))
                # print (self.datos)
                # print (erroresCoficicacion)

    def retornaDatos(self):

        self.done(1)

        if (self.operacion == True):

            return (self.db)

        else:

            sql = jsonEntrada()
            resCount = executeQuery(self.conn , self.cur , sql["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl)))
            self.done(1)

            if(self.inputNameTbl != None) and (resCount[0][0]  != 0):
                return (self.inputNameTbl , self.dataEncode)

            if(self.inputNameTbl == None) or (resCount[0][0]  == 0):
                return (self.inputNameTbl , 0)