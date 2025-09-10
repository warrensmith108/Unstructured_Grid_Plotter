

#################################################################
#  This script contains "utility" functions to keep the main scripts cleaner
# ################################################################

import plotter_config as pc

import numpy as np
from matplotlib.colors import ListedColormap, BoundaryNorm
import os
import netCDF4 as nc4
from scipy.interpolate import RegularGridInterpolator
from scipy.interpolate import interp1d

def alt2prs(alts, H, P0):
    result = P0*np.exp(-1.0*alts/H)
    return result
      
def prs2alt(prs, H, P0):
    result = -1.0*H*np.log(prs/P0)
    return result


### This subroutine gets a variable array from a defined model output file
def get_var_array(FILE, var_strs, t):

    ncfile = nc4.Dataset(FILE)

    var_arr = ncfile.variables[var_strs[0]][:]
    if len(var_strs) > 1: 
        for sub_var in var_strs[1:]:  # Loop over all the sub variables if there are more than
            curr_var = ncfile.variables[sub_var][:]
        var_arr = var_arr + curr_var
        
    #print(np.shape(var_arr))
    
    # We assume that all these grid are unstructured.  If you are trying to plot output from a structured grid, you're going to have a bad time with this code
    if   len(np.shape(var_arr)) == 3: var_arr = np.squeeze(var_arr[t,:,:])
    elif len(np.shape(var_arr)) == 2: var_arr = np.squeeze(var_arr[t,:])
    
    lon = ncfile.variables['lon'][:]
    lat = ncfile.variables['lat'][:]
    
    return var_arr, lon, lat


### This subroutine will interpolate an unstructured variable field (dimensions of lev x pt) to a specific pressure level 
### with help from the model pressure field (dimension of lev x pt, units of Pa)
def interp_to_prslev(FILE, var_strs, prs_var_str, t, plot_lev, var_name, valid_datestr):

    print('Interpolating ' + var_name + ' to the ' + str(plot_lev) + 'hPa surface at ' + valid_datestr)
        
    # Get the unstructured arrays that we can use to convert to a structured grid
    var_arr, lon_raw, lat_raw = get_var_array(FILE, var_strs, t)
    P_arr, lon_raw, lat_raw   = get_var_array(FILE, [prs_var_str], t) 

    #print('var shape = ', np.shape(var_arr))

    P_arr = P_arr/100.   # Convert to hPa
    
    #print('var_arr shape', np.shape(var_arr))        
    
    dec_inds = []

    lon_unstruc = lon_raw
    lat_unstruc = lat_raw

    if len(np.shape(var_arr)) == 2: 
        
        for pt in range(np.shape(var_arr)[1]):
            #if pt % 100000 == 0: print('Correcting pressures at lat index ', pt)

            # Find the decimal index of the plot level
            dec_index = np.interp(plot_lev, P_arr[:,pt], np.arange(np.shape(P_arr)[0]))

            dec_inds.append([dec_index,pt])

        #print('Shape of input = ', np.shape(dec_inds))
        
        f_var = RegularGridInterpolator((np.arange(np.shape(P_arr)[0]), np.arange(np.shape(P_arr)[1])), var_arr)
        var_plev_unstruc = f_var(dec_inds)

    if len(np.shape(var_arr)) == 1: 

        var_plev_unstruc = var_arr      

    return var_plev_unstruc, lon_unstruc, lat_unstruc


### This script retrieves the unstructured grid model output along a vertical section
def get_cross_sect(FILE, var_strs, prs_var_str, t, cs, plot_var_name, valid_datestr):

    print('Calculating a ' + cs + ' vertical cross section for ' + plot_var_name + ' at ' +  valid_datestr) 

    prs_plot_array = np.arange(10,1001,5)  ### The pressure grid that we will interpolate each model point to
    
    ### Get the raw unstructured variable and pressure information
    var_arr, lon_raw, lat_raw = get_var_array(FILE, var_strs, t)
    P_arr, lon_raw, lat_raw   = get_var_array(FILE, [prs_var_str], t) 
    PS_arr, lon_raw, lat_raw   = get_var_array(FILE, [prs_var_str], t) 

    P_arr = P_arr/100. # Convert to hPa

    ### The general premise we will follow here is to step by a small increment in lat and lon from one boundary 
    ### to the other and find the nearest unstructured grid point to that point, then interpolate in pressure
    ### to the prs_plot_array field defined above

    cs_bnds = pc.cross_section_loc[cs]  ### Boundaries of the cross section from plotter_config.py
    
    ### Number of points we will use to step between cross section boundaries, based on the plotter_config setting
    cs_npts = int(np.max([cs_bnds[1][0]-cs_bnds[0][0], cs_bnds[1][1]-cs_bnds[0][1]])/pc.cross_sect_res)+1
    
    lon_curtain = np.linspace(cs_bnds[0][0], cs_bnds[1][0], num=cs_npts)
    lat_curtain = np.linspace(cs_bnds[0][1], cs_bnds[1][1], num=cs_npts)
    var_curtain = np.zeros((len(prs_plot_array),1))-999  ### Array that will be filled with cross section information
    
    for pt in range(cs_npts):

        curr_ind = np.argmin(np.sqrt(((lon_raw - lon_curtain[pt])**2) + ((lat_raw - lat_curtain[pt])**2)))

        curr_var_prof = np.array(np.squeeze(var_arr[:,curr_ind]))
        curr_prs = np.array(np.squeeze(P_arr[:,curr_ind]))

        curr_f_prs = interp1d(curr_prs, curr_var_prof, bounds_error=False, fill_value=-999)
        
        var_curtain = np.append(var_curtain, curr_f_prs(prs_plot_array)[:,None], axis=1)

    return var_curtain[:,1:], lon_curtain, lat_curtain, prs_plot_array


def get_colorbar(cbar_dir, var, plot_lev, cbar=0, var_min=0, var_max=100):

    cbarfile = 'rgb' + str(cbar) + '.txt'
    levelfile = 'levels_' + var + '.txt'
    rgb      = np.loadtxt(cbar_dir+cbarfile, skiprows=3, usecols=(0,1,2))
    rgb_under = rgb[0,:]
    rgb_over  = rgb[-1,:]
    rgb = rgb[1:-1,:]
    rgb = rgb / 255. # normalize

    # If the colorbar file exists, read it.  Otherwise, don't bother
    if os.path.isfile(cbar_dir + levelfile):

        # Read in the first line of the level file to see what levels are in the file
        prslevs = np.loadtxt(cbar_dir+levelfile, max_rows=1)
        
        # Create a flag variable indicating whether there are different cbar levels for different cross sections
        if (-1 in prslevs): lev_flag = 0
        else: lev_flag = 1
        
        # Read the whole file and use the number of columns to make the output 2d
        # If this colorbar has only one set of levels for every cross section then use it.
        # Otherwise, strip out the appropriate one    
        if lev_flag == 0: 
            all_levels = np.loadtxt(cbar_dir+levelfile, skiprows=1)
            levels = all_levels
        else: 
            all_levels = np.loadtxt(cbar_dir+levelfile, skiprows=1, usecols=np.arange(len(prslevs)))
            levels = all_levels[:,list(prslevs).index(plot_lev)]
            levels = levels[levels > -900] 

    else: 

        print('!!!!!! WARNING !!!!!! NO COLORBAR FOUND..... Define one in colorbars otherwise dont be surprised if you dislike the result...')    
        levels = np.arange(var_min, var_max, (var_max-var_min)/21.)  # This is just a crude guess, defining a colorbar is better
        print('Best guess colorbar levels: ', levels)
        
    colormap = ListedColormap(rgb, N=len(levels)-1)
    colormap.set_under(rgb_under/255.)
    colormap.set_over(rgb_over/255.)
    norm = BoundaryNorm(levels, colormap.N)

    return levels, colormap, norm

    
def create_geo_circle(xy=(0,0), r=1):
    lat_array = []
    lon_array = []
    for angle in range(0,360):
        lat, lon = _get_location(xy=xy, angle=angle, distance=r)
        lat_array.append(lat)
        lon_array.append(lon)
    return lon_array, lat_array


def _get_location(xy=(0,0), angle=0, distance=1):
    x = xy[0] * np.pi / 180.
    y = xy[1] * np.pi / 180.
    angle = angle / 90 * np.pi / 2
    R = 6378.1 # radius of earth in km
    distance = distance / R

    lat = np.arcsin(np.sin(y)*np.cos(distance) + np.cos(y)*np.sin(distance)*np.cos(angle))
    lon = x + np.arctan2(np.sin(angle)*np.sin(distance)*np.cos(y), np.cos(distance) - np.sin(y)*np.sin(lat))

    lat = 180. * lat / np.pi
    lon = 180. * lon / np.pi

    return lat, lon


def moving_window_smooth(data, width=1):
    data_copy = np.copy(data)
    smoothed = np.zeros(data_copy.shape)
    for ix in range(data_copy.shape[0]):
        for iy in range(data_copy.shape[1]):
            smoothed[ix,iy] = np.nanmean(data_copy[ix-width:ix+width,iy-width:iy+width])
    return smoothed    
    
