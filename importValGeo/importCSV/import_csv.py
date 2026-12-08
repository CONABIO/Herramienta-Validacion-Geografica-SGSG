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

ui_dlg, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'ui_importcsv.ui'))
currentPath = os.path.dirname(__file__)

from conabio.importValGeo.tools.funjson import *
from conabio.importValGeo.tools.funval import *

class dialogCSV (QtWidgets.QDialog, ui_dlg):
    def __init__(self, iface, conn , cur , parent): 
        super(dialogCSV, self).__init__(parent)
        self.iface = iface
        self.parent = parent
        self.canvas = self.iface.mapCanvas()
        self.setupUi(self)

        self.conn = conn
        self.cur = cur
        self.camposLlenado() #Aquí va correctamente para limpiar los cbox desde el inicio

        self.progressBarValida.setValue(0)
        self.progressBarImport.setValue(0)
        self.inputNameTbl = None
        self.tabWidget.setCurrentIndex(0)

        self.btnExplorar.clicked.connect(self.formatoArchivo)
        self.checkBoxEnca.toggled.connect(self.cargarCampos)
        self.btnValidar.clicked.connect(self.validarInfo)
        self.btnImportar.clicked.connect(self.importarInfo)
        self.radioSexa = False

    def camposLlenado( self ):

        self.pathArchivo = unicode(self.inputArchivo.displayText())

        if (self.pathArchivo == None) or (self.pathArchivo == ""):

            qtCampos = [self.cboxCodif , self.cboxText , self.cboxDecimal ,  self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
            jsonDatos = ["codificacion" , "csvTexto" , "csvDecimal" , "cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]

        if (self.pathArchivo != None) and (self.pathArchivo != ""):
            qtCampos = [self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
            jsonDatos = ["cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc"]


        cboxLlenado(qtCampos , jsonDatos , self.tabWidget.currentIndex())

    def formatoArchivo(self):

        browse_outfile( self , "Seleccione el archivo csv ","Archivos csv (*.csv)", "texto" , self.inputArchivo)
        self.tabWidget.setCurrentIndex(0)

    def cargarCampos( self , isChecked):

        self.pathArchivo = unicode(self.inputArchivo.displayText())

        if(isChecked):
            if (self.pathArchivo != None) and (self.pathArchivo != ""):
                self.camposLlenado()
                self.leerEncabezado(isChecked)
                self.radioDecimal.setChecked(False)

            else:
                mensajeTexto("Seleccione un archivo de entrada", u"Error:")
                self.camposLlenado()
                self.checkBoxEnca.setChecked(False)
                # self.radioDecimal.setChecked(False)
        else:
            self.camposLlenado()
            self.leerEncabezado(isChecked)
            self.radioDecimal.setChecked(False)

    def leerEncabezado (self , isChecked):

        qtCampos = [self.cboxCodif , self.cboxDecimal , self.cboxText ]
        jsonDatos = ["codificacion" , "csvDecimal" , "csvTexto" ]
        error = camposValida(qtCampos , jsonDatos , u"Error de datos de entrada" , "selectBox")

        if(error != True):

            self.idCodif = self.cboxCodif.itemData(self.cboxCodif.currentIndex())

            fields = []

            if (self.idCodif == "unicode"):
                with open(self.pathArchivo, mode = 'r') as fin:
                    reader = csv.DictReader(fin)
                    fields = reader.fieldnames

                fin.close()

            else:
                with open(self.pathArchivo, mode = 'r', encoding = self.idCodif ) as fin:
                    reader = csv.DictReader(fin)
                    fields = reader.fieldnames

                fin.close()

            if(len(fields) != 0):
                qtCampos = [self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
                colum = -1
                i= 0
                for nomcolum in fields:
                    colum += 1
                    i += 1

                    if(isChecked == True):
                        acualizaComboBox(qtCampos , i, repaceComillas(unicode(nomcolum)) , colum , "camposVal")

                    if(isChecked == False):
                        nomcolum = "columna "+unicode(str(i))
                        acualizaComboBox(qtCampos , i, repaceComillas(unicode(nomcolum)) , colum , "camposVal")

                cboxLocNA = qtCampos[6].itemData(qtCampos[6].currentIndex())

                if(cboxLocNA == "index"):
                    i += 1
                    qtCampos[6].addItem("No aplica" , "NA") 
                    qtCampos[6].setCurrentIndex(i)
                else:
                    qtCampos[6].addItem("No aplica" , "NA")

    def validarInfo (self):

        self.progressBarValida.setValue(0)
        self.inputNameTbl = unicode(self.nombreTabla.displayText())

        if(len(self.inputNameTbl) <= 0):
            mensajeTexto( "Ingrese un nombre para crear la tabla" , u"Error:")

        else:
            qtCampos = [self.cboxCodif , self.cboxDecimal , self.cboxText , self.cboxId , self.cboxPais , self.cboxEdo , self.cboxMuni, self.cboxLat , self.cboxLong , self.cboxLoc]
            jsonDatos = ["codificacion" , "csvDecimal" , "csvTexto" , "cboxId" , "cboxPais" , "cboxEdo" , "cboxMuni" , "cboxLat" , "cboxLong" , "cboxLoc" ]
            error = camposValida(qtCampos , jsonDatos , u"Error de datos de entrada" , "selectBox")

            if(error == False):

                nameColumns = []
                self.idColumns = []

                i = -1
                for name in qtCampos:
                    i += 1
                    if(i > 2):
                        self.idColumns.append(qtCampos[i].itemData(qtCampos[i].currentIndex()))

                        if(qtCampos[i].currentText() == 'No aplica'):
                            nameColumns.append("Localidad")
                        else:
                            nameColumns.append(repaceComillas(qtCampos[i].currentText()))

                qtColumns = ';'.join(nameColumns)
                self.tblDatos = qtDatosTitulo(qtColumns , int(len(nameColumns)) , self.tabDatos , 512 , 339)

                rows = -1
                erroresCoficicacion = []
                self.dataEncode = []

                self.iface.messageBar().pushMessage( u"Cargando información de : "+ unicode(self.inputNameTbl) , Qgis.Success, 25) 

                self.datos = self.leerDatos()

                if type(self.datos) == list:

                    for index in range( len(self.datos)):
                        error = False

                        if(index != 0):
                            rows += 1

                            if(rows <= 1000) or (rows == len(self.datos)):
                                self.tblDatos.insertRow(rows)

                            idval = self.datos[index][int(self.idColumns[0])]
                            pais = self.datos[index][int(self.idColumns[1])]
                            estado = self.datos[index][int(self.idColumns[2])]
                            municipio =self.datos[index][int(self.idColumns[3])]
                            latitud = self.datos[index][int(self.idColumns[4])]
                            longitud = self.datos[index][int(self.idColumns[5])]


                            if(self.idColumns[6] == "NA"):
                                localidad = 'cambianulo'
                            else:
                                localidad = self.datos[index][int(self.idColumns[6])]

                            # print (idval , pais , estado , municipio , latitud , longitud , localidad)
                            valCampos = [idval , pais , estado , municipio , latitud , longitud , localidad]

                            j = -1
                            valuesEncode = []
                            for nomcolum in valCampos:
                                j += 1

                                if(rows <= 1000) or (rows == len(self.datos)):
                                    if type(nomcolum) == int or type(nomcolum) == float:
                                        qtDatosLabel( rows , j , self.tblDatos , nomcolum)

                                    else:
                                        if(nomcolum == NULL or nomcolum == "NULL" or nomcolum == "cambianulo"):
                                            qtDatosLabel( rows , j , self.tblDatos , "")
                                        else:
                                            qtDatosLabel( rows , j , self.tblDatos , repaceComillas(unicode(nomcolum)))

                                if type(nomcolum) == int or type(nomcolum) == float:
                                    valuesEncode.append(nomcolum)
                                else:
                                    if(nomcolum == NULL or nomcolum == "NULL"):
                                        valuesEncode.append('cambianulo')
                                    else:
                                        valuesEncode.append(repaceComillas(unicode(nomcolum))) 

                            self.dataEncode.append(valuesEncode)

                            if(rows != 0):
                                #val = int(( rows * 100 ) / len(self.datos)) #CREO LE FALTA - 1 AL LEN PORQUE LOS DATOS TAMBIÉN CONSIDERAN LOS ENCABEZADOS
                                val = int(( rows * 100 ) / len(self.datos) - 1)
                                self.progressBarValida.setValue(int(val))

                    if len (erroresCoficicacion) >= 1:
                        mensajeTexto(erroresCoficicacion , u"Error de codificación")

                    self.tabWidget.setCurrentIndex(1)
                    self.progressBarValida.setValue(100)
                    self.conn.commit()

                else:
                    mensajeTexto("Fila", self.datos)

    def leerDatos(self):

        self.idCodif = self.cboxCodif.itemData(self.cboxCodif.currentIndex())
        self.idText = str(self.cboxText.itemData(self.cboxText.currentIndex()))
        self.idDeci = str(self.cboxDecimal.itemData(self.cboxDecimal.currentIndex()))
        self.encabezado = self.checkBoxEnca.isChecked()
        cboxLocNA = self.cboxLoc.itemData(self.cboxLoc.currentIndex())
        erroresCoficicacion = []

        if (self.pathArchivo != None) and (self.pathArchivo != ""):

            if self.idCodif == "unicode":
                with open(self.pathArchivo, 'r', newline='') as csvfile:
                    archivo = csv.reader(csvfile, delimiter=self.idText, quotechar=self.idDeci, quoting = csv.QUOTE_MINIMAL)
                    datos = leerCSVBytes (self.pathArchivo, archivo, self.idCodif, self.encabezado, cboxLocNA)

                csvfile.close()

            else:
                with open(self.pathArchivo, 'r', encoding=self.idCodif, newline='') as csvfile:
                    archivo = csv.reader(csvfile, delimiter=self.idText, quotechar=self.idDeci, quoting = csv.QUOTE_MINIMAL)
                    datos = leerCSVBytes (self.pathArchivo, archivo, self.idCodif, self.encabezado, cboxLocNA)

                csvfile.close()

            return  datos

    def importarInfo (self):

        formato = jsonEntrada()

        self.inputNameTbl = unicode(self.nombreTabla.displayText())

        if(len(self.inputNameTbl) <= 0):
            mensajeTexto( "Ingrese un nombre para crear la tabla" , u"Error:")

        else:
            if(self.radioDecimal.isChecked()  == False) and (self.radioSexa  == False):
                mensajeTexto( "Selecciona en que tipo de coordenadas se\nencuentra la 'Latitud' y 'Longitud'" , u"Error:")
                self.tabWidget.setCurrentIndex(0)

            else:
                sql = jsonEntrada()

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
                        i = -1

                        for idval, nompais, nomedo, nommun, latitud, longitud , localidad in self.dataEncode:
                            i += 1

                            items = [novalido.upper() for novalido in sql["noValidos"][0]["noval"]]

                            if(longitud == NULL ) or (latitud == NULL ) or (str(longitud).upper() in items) or (str(latitud).upper() in items):

                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , "
                                sqLite += "'"+unicode(latitud).strip()+"' ,  '"+unicode(longitud).strip()+"' ) "
                                
                                executeQuery(self.conn , self.cur , sqLite)
                                sqLite = ""

                            elif(longitud == "cambianulo" ) or (latitud == "cambianulo" ):

                                sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais).strip()+"' , "
                                sqLite += "'"+unicode(nomedo).strip()+"' ,  '"+unicode(nommun).strip()+"' , "
                                sqLite += "'"+unicode(localidad).strip()+"' , "

                                if(longitud == "cambianulo" ) and (latitud == "cambianulo" ):
                                    sqLite += " NULL ,  NULL ) "

                                elif(longitud == "cambianulo" ) and (latitud != "cambianulo" ):
                                    sqLite += " NULL ,  '"+unicode(longitud).strip()+"' ) "

                                elif(longitud != "cambianulo" ) and (latitud == "cambianulo" ):
                                    sqLite += "'"+unicode(latitud).strip()+"' ,  NULL ) "
                                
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
                                    sqLite = ""
                                
                                else:
                                    sqLite = ""+unicode(sql["sql"][0]["insertaTabla"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos"))+" "
                                    sqLite += "( "+unicode(str(i))+" , '"+unicode(idval)+"' ,  '"+unicode(nompais)+"' , "
                                    sqLite += "'"+unicode(nomedo)+"' ,  '"+unicode(nommun)+"' , "
                                    sqLite += "'"+unicode(localidad).strip()+"' , "
                                    sqLite += "'"+unicode(latitud)+"' ,  '"+unicode(longitud)+"' ) "
     
                                    executeQuery(self.conn , self.cur , sqLite)
                                    sqLite = ""
                                    #self.conn.commit()

                            val = int(( i * 100 ) / len(self.dataEncode))
                            self.progressBarImport.setValue(int(val))

                        tablas = [unicode(self.inputNameTbl) , unicode(self.inputNameTbl)+"_nulos"]
                        campos = ["idval" , "nompais" , "nomedo" , "nommun" , "nomloc" , "latitud" , "longitud"]

                        for nameTable in tablas:
                            for nameCampo in campos:
                                resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'cambianulo\' OR "'+nameCampo+'" = \'NULL\' ')
                                resSql = executeQuery(self.conn , self.cur , 'UPDATE "'+unicode(nameTable)+'" SET  "'+nameCampo+'" = NULL WHERE  "'+nameCampo+'" = \'null\' OR "'+nameCampo+'" = \'NULL\'')

                        sqLite = ""+unicode(formato["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl) + "_nulos" ))+" "
                        resSql = executeQuery(self.conn , self.cur , sqLite)

                        if(resSql[0][0] != 0): 
                            mensajeTexto("En la base '"+unicode(self.inputNameTbl) +"' existen "+unicode(str(resSql[0][0]))+" registros\ncon coordenadas no validas" , "Error" )

                        self.conn.commit()
                        self.retornaDatos()

    def retornaDatos(self):

        sql = jsonEntrada()
        resCount = executeQuery(self.conn , self.cur , sql["sql"][0]["selectCountTable"].replace("{#param}" , unicode(self.inputNameTbl)))
        self.done(1)

        if (self.inputNameTbl == None) or (resCount  == False):
            return (self.inputNameTbl , 0)

        if(self.inputNameTbl != None) and (resCount[0][0]  != 0):
            return (self.inputNameTbl , len(self.dataEncode))

        if(self.inputNameTbl == None) or (resCount[0][0]  == 0):
            return (self.inputNameTbl , 0)