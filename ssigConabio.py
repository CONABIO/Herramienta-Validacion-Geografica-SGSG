# -*- coding: utf-8 -*-
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from qgis.gui import *
from qgis.core import *

from .resources import *
import os.path
import sys

#sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/importGeorrefConabio'))
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/importValGeo'))
#sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/importAcervo'))

#import georref_dialog
import ssigValidaConabio

class ssig_menu:
    def __init__(self, iface):

        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        locale = QSettings().value('locale/userLocale')[0:2]
        locale_path = os.path.join(self.plugin_dir, 'i18n', 'ssig_val_geo_{}.qm'.format(locale))

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)

            if qVersion() > '4.3.3':
                QCoreApplication.installTranslator(self.translator)
        
        self.actions = []
        self.toolbar = self.iface.addToolBar(u'CONABIO')
        self.toolbar.setObjectName(u'CONABIO')

        self.ssig_menu = None

    def tr(self, message):
        return QCoreApplication.translate('CONABIO', message)

    def add_action(self, icon_path, text,  callback, enabled_flag=True,  add_to_menu=True,  add_to_toolbar=True, status_tip=None, whats_this=None, parent=None):

        icon = QIcon(self.plugin_dir +""+icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip is not None:
            action.setStatusTip(status_tip)

        if whats_this is not None:
            action.setWhatsThis(whats_this)

        if add_to_toolbar:
            self.toolbar.addAction(action)

        self.actions.append(action)

        return action

    def ssig_add_submenu(self, submenu):
        if self.ssig_menu != None:
            self.ssig_menu.addMenu(submenu)
        else:
            self.iface.addPluginToMenu("&mmqgis", submenu.menuAction())

    def initGui(self):

        self.ssig_menu = QMenu(QCoreApplication.translate("ssig", "CONABIO"))
        self.iface.mainWindow().menuBar().insertMenu(self.iface.firstRightStandardMenu().menuAction(), self.ssig_menu)

        # self.acerConabio_menu = QMenu(QCoreApplication.translate("ssig", u"&Cartografía"))
        # self.ssig_add_submenu(self.acerConabio_menu)

        # acer = self.add_action('/iconos/acer.png', text=self.tr(u'Acervo Cartográfico'),   callback=self.acervoCartografico,         parent=self.iface.mainWindow())
        # self.acerConabio_menu.addAction(acer)

        # self.geoConabio_menu = QMenu(QCoreApplication.translate("ssig", u"&Georreferenciación"))
        # self.ssig_add_submenu(self.geoConabio_menu)

        # georref = self.add_action('/iconos/icon.png', text=self.tr(u'Revisión Georref'),   callback=self.georrefConabio,         parent=self.iface.mainWindow())
        # self.geoConabio_menu.addAction(georref)

        self.validConabio_menu = QMenu(QCoreApplication.translate("ssig", u"&Validación"))
        self.ssig_add_submenu(self.validConabio_menu)

        valgeo = self.add_action('/iconos/valgeo.png', text=self.tr(u'Validación Geográfica'),   callback=self.validaConabio,         parent=self.iface.mainWindow())
        self.validConabio_menu.addAction(valgeo)

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(
                self.tr(u'&ssig'),
                action)
            self.iface.removeToolBarIcon(action)
        del self.toolbar

    def georrefConabio(self):
        self.dlgGeorref = georref_dialog.georrefDialog(self.iface , None  )
        self.dlgGeorref.show()
        result = self.dlgGeorref.exec_()
        if result:
            pass

    def validaConabio(self):
        self.dlgValida = ssigValidaConabio.ssigDialogValida(self.iface , None  , os.path.dirname(os.path.abspath(__file__)))
        self.dlgValida.show()
        result = self.dlgValida.exec_()
        if result:
            pass

    def acervoCartografico(self):
        self.dlgAcervo = ssigConabio_dialog.ssigDialog(self.iface , None  )
        self.dlgAcervo.show()
        result = self.dlgAcervo.exec_()
        if result:
            pass
