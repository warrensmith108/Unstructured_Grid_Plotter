########  This file is intended to serve as a database for information about chemical species
########  needed to properly plot them.  It also defines the cross sections that should be 
########  plotted for each.  

# Define the plot range here and the desired resolution of the "regridded" plot field
lat_max = 60
lat_min = 0
lon_max = 180
lon_min = 0

### Set the step between vertical cross section points (degrees).  For wider cross sections, 
### this should be set to a larger value. It can be smaller if a refined region is targeted
cross_sect_res = 0.1  

### Define the boundaries for different cross sections
cross_section_loc = \
    {
     '25N':[[50,25],[150,25]],  ### Lon 0, Lat 0, Lon 1, Lat 1
    }

# Information for the fields that are desired to be plotted is below. 
# For each entry:
#    - 'vars' specifies the model output fields that should be summed to comprise the plotted variable.  This is useful
#      especially for aerosol species, which have size mode information contained in different output variables
#    - 'lab' is the label for this field that should go on plots.  This allows for subscripts in chemical fields
#    - 'mod' is the scalar modifier for the field that can convert the model output to the desired unit
#    - 'unit' is the desired unit to be printed on the plots
#    - 'plot_levs' lists the pressure levels (hPa) that map plots should be made at. If this is blank, no map plots of 
#      this field will be generated.
#    - 'cross_sects' lists the vertical cross section plots that should be made.  These must correspond to an entry in 
#      cross_section_loc above, or an error will result. If this is blank, no cross sections of this field will be generated.

var_info = \
    {
    'CO': {
            'vars':['CO'],      # Variable arrays that should be summed to calculate the field for plotting
            'lab':'CO',         # Long name of the specie to be printed on plots
            'mod':1e9,          # Scalar modifier for the field
            'unit':'ppbv',      # Unit to be printed on the plots
            'plot_levs':[100,150],#[150,200,850],  # The levels that map plots should be made at
            'cross_sects':['25N'],   # The vertical cross sections that should be made (must be defined above)
          },
    'SO2': {
            'vars':['SO2'],
            'lab':'SO$_2$',
            'mod':1e12,
            'unit':'pptv',   
            'plot_levs':[],    # The levels that map plots should be made at
            'cross_sects':[],        
          },
    'O3': {
            'vars':['O3'],
            'lab':'O$_3$',
            'mod':1e9,
            'unit':'ppbv',   
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },
    'NOx': {
            'vars':['NO','NO2'],
            'lab':'NO$_x$',
            'mod':1e12,
            'unit':'pptv',   
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },        
    'CH2O': {
            'vars':['CH2O'],
            'lab':'CH$_2$O',
            'mod':1e12,
            'unit':'pptv',   
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },        
    'C3H8': {
            'vars':['C3H8'],
            'lab':'C$_3$H$_8$',
            'mod':1e12,
            'unit':'pptv',   
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },            
    'BENZENE': {
            'vars':['BENZENE'],
            'lab':'Benzene',
            'mod':1e12,
            'unit':'pptv',   
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },  
    'ZMMU': {
            'vars':['ZMMU'],
            'lab':'ZM Updraft Mass Flux',
            'mod':3600,
            'unit':'kg/m2/hr',   
            'plot_levs':[600],    # The levels that map plots should be made at
            'cross_sects':[],        
          },          
    'SO4': {
            'vars':['so4_a1','so4_a2','so4_a3'],  
            'lab':'SO$_4$',
            'mod':1013.*100.*1e9/(273.*286.9969),  # Conversion from kg/kg to ug/m3
            'unit':'ug m$^{-3}$',     
            'plot_levs':[150],    # The levels that map plots should be made at
            'cross_sects':[],        
          },                 
    'PCONVT': {
            'vars':['PCONVT'],  
            'lab':'Cloud Top',
            'mod':0.01,  # Conversion from Pa to hPa
            'unit':'hPa',     
            'plot_levs':[0],    # The levels that map plots should be made at, just do 0 for fields with no altitude info
            'cross_sects':[],   
            'cbar':1,
           },
    'ZM_MF': {
            'vars':['CMFMC_DP'],  
            'lab':'ZM Deep Conv Mass Flux',
            'mod':1,  # Conversion from Pa to hPa
            'unit':'kg/m2/s',     
            'plot_levs':[500],    # The levels that map plots should be made at, just do 0 for fields with no altitude info
            'cross_sects':[],
            'lev':'PINT'
          },   
    }
