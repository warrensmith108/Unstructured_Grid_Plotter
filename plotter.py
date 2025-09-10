

###################################################################
# This script actually handles the plotting
# ##################################################################

import numpy as np
import plotter_config as pc
import utils
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import geoviews.feature as gf
import holoviews as hv
import matplotlib.ticker as mticker


### This function is originally from Danny Leung
def makeplot_reg(title, colormap, norm, projection, xlim, ylim, global_extent, pixel_ratio, fig_size, clabel, data_in):
    
    data = data_in.plot.rasterize(
        method="point",
        projection=projection,
        backend="matplotlib",
        fig_size=fig_size,
        pixel_ratio=pixel_ratio,
        cmap=colormap,
        norm=norm,
        clabel=clabel, 
        fontscale=12,
    ).opts(title=title, xlim=xlim, ylim=ylim)

    plot = data
    #plt.rcParams['figure.facecolor'] = 'white'
    return plot


### This function is originally from Danny Leung
def makeplot_reg_noraster(title, colormap, projection, xlim, ylim, clim, global_extent, fig_size, clabel, data_in):
    data = data_in.plot(
        #method="point",
        projection=projection,
        backend="matplotlib",
        #fig_size=fig_size,
        #pixel_ratio=pixel_ratio,
        cmap=colormap,
        #norm=norm,
        clabel=clabel, 
        fontscale=12,
        clim=clim
    ).opts(title=title, xlim=xlim, ylim=ylim, fig_size=1600, aspect=1.5)

    plot = data
    #plt.rcParams['figure.facecolor'] = 'white'
    return plot


### This function is originally from Danny Leung
def features(projection, linewidth=2, scale="50m"):
    return gf.coastline(projection=projection, linewidth=linewidth, scale=scale) * gf.borders(linewidth=linewidth)


### This function uses Uxarray to generate a map plot. This uses rasterization and is faster than the previous method of 
### regridding the unstructured grid to a regular grid to use matplotlib contourf. It's worth noting that there is still
### plenty of room to improve the appearance of these map plots, including lat / lon labeling and adding dynamical field
### overlays. Users are encouraged to make these improvements if they will be beneficial, for now the plots are preliminary.
def plot_map(plot_var_name, plot_lev, var_plot_unstruc_ux, valid_datestr, refine_center, sim, cbar_dir, PLOTDIR):

    cbar_lev, cbar_rgb, norm = utils.get_colorbar(cbar_dir, plot_var_name, plot_lev, cbar=0, var_min = 0, var_max = np.max(var_plot_unstruc_ux))    

    lon_bounds = (refine_center[0]-30,refine_center[0]+30)  ###  
    lat_bounds = (refine_center[1]-30,refine_center[1]+30)  ###  

    print(lon_bounds)
    print(lat_bounds)

    #########  Generate the plot using Uxarray
    
    #p1 = makeplot_reg_noraster(plot_var_name + '_' + str(plot_lev) + ' hPa', cbar_rgb, ccrs.PlateCarree(), (pc.lon_min, pc.lon_max), (pc.lat_min, pc.lat_max), (0,130), False, 1600, plot_var_name, var_plot_unstruc_ux)
    
    p1 = makeplot_reg(plot_var_name + '_' + str(plot_lev) + ' hPa on ' + valid_datestr, cbar_rgb, norm, ccrs.PlateCarree(), (pc.lon_min, pc.lon_max), (pc.lat_min, pc.lat_max), False, 0.8, 1600, plot_var_name + '(' + pc.var_info[plot_var_name]['unit'] + ')', var_plot_unstruc_ux)
    p1 = p1 * features(ccrs.PlateCarree())
    
    var_subset1 = var_plot_unstruc_ux.subset.bounding_box(lon_bounds,lat_bounds)
    
    p2 = makeplot_reg(plot_var_name + '_' + str(plot_lev) + ' hPa on ' + valid_datestr, cbar_rgb, norm, ccrs.PlateCarree(), lon_bounds, lat_bounds, False, 2, 1600, plot_var_name + '(' + pc.var_info[plot_var_name]['unit'] + ')', var_subset1)
    p2 = p2 * features(ccrs.PlateCarree())
    
    var_subset2 = var_plot_unstruc_ux.subset.bounding_circle(
        center_coord=refine_center,   # (longitude, latitude)
        r=13           # in degrees
    )
    
    p3 = makeplot_reg(plot_var_name + '_' + str(plot_lev) + ' hPa on ' + valid_datestr, cbar_rgb, norm, ccrs.PlateCarree(), lon_bounds, lat_bounds, False, 2, 1600, plot_var_name + '(' + pc.var_info[plot_var_name]['unit'] + ')', var_subset2)
    p3 = p3 * features(ccrs.PlateCarree())

    refine_circ1 = hv.Ellipse(refine_center[0], refine_center[1], 17).opts(color='magenta', linewidth=3)
    refine_circ2 = hv.Ellipse(refine_center[0], refine_center[1], 40).opts(color='magenta', linewidth=1)    

    combined = p1*p2*p3*refine_circ1*refine_circ2
    #combined = p3
    
    combined.opts(
        fig_size=1600,
        title=plot_var_name + '_' + str(plot_lev) + ' hPa on ' + valid_datestr,
        projection=ccrs.PlateCarree(),
    )

    #hv.save(p1, PLOTDIR + sim + '_' + plot_var_name + '_' + str(plot_lev) + 'hPa_' + valid_datestr + 'Z_p1.png', fmt='png')
    #hv.save(p2, PLOTDIR + sim + '_' + plot_var_name + '_' + str(plot_lev) + 'hPa_' + valid_datestr + 'Z_p2.png', fmt='png')
    #hv.save(p3, PLOTDIR + sim + '_' + plot_var_name + '_' + str(plot_lev) + 'hPa_' + valid_datestr + 'Z_p3.png', fmt='png')
    hv.save(combined, PLOTDIR + sim + '_' + plot_var_name + '_' + str(plot_lev) + 'hPa_' + valid_datestr + 'Z.png', fmt='png')


### This script plots vertical cross sections by finding the nearest unstructured grid point to incremental points between the defined 
### cross section limits. Plotting is done in matplotlib because rasterization with Uxarray does not add the same value.
def plot_cross_sect(var_curtain, lon_curtain, lat_curtain, prs_levels, plot_var_name, sim, cs, valid_datestr, cbar_dir, PLOTDIR):

    ### Depending on the cross section boundaries, determine whether lon or lat will be on the x axis
    if lon_curtain[-1]-lon_curtain[0] >= lat_curtain[-1]-lat_curtain[0]:
        plot_x = lon_curtain
        xlab = 'Longitude (E)'
    else: 
        plot_x = lat_curtain
        xlab = 'Latitude (N)'

    cbar_lev, cbar_rgb, norm = utils.get_colorbar(cbar_dir, plot_var_name, 0, cbar=0)
    
    ### Set up the plot
    fig = plt.figure(figsize=(12,9), constrained_layout=False)
    contouraxes = [0.12,0.27,0.78,0.6]
    cbaraxes = [0.20,0.15,0.60,0.02]
    ax = plt.subplot(111)    
    ax.set_position(contouraxes)

    ### Contour plot for the variable cross section
    cf = ax.contourf(plot_x, prs_levels, var_curtain, levels=cbar_lev, norm=norm, cmap=cbar_rgb, extend='both')

    cbaxes = fig.add_axes(cbaraxes)
    cbar = plt.colorbar(cf, cax=cbaxes, orientation='horizontal', spacing='uniform', ticks=cbar_lev[::4], shrink=.2)
    cbar.set_label(label = plot_var_name + ' (' + pc.var_info[plot_var_name]['unit'] + ')', weight = 'bold', size = 22)

    ax.set_yscale('log')
    ax.set_ylim(1000,70)
    ax.get_yaxis().set_major_formatter(mticker.ScalarFormatter())
    ax.set_ylabel('Pressure (hPa)', fontweight = 'bold', fontsize = 22)
    ax.set_xlabel(xlab, fontweight = 'bold', fontsize = 22)
    ax.set_title(sim + ' ' + plot_var_name + ' ' + cs, fontsize = 24, fontweight = 'bold')

    for tick in ax.xaxis.get_major_ticks():
        tick.label1.set_fontweight('medium')
        tick.label1.set_fontsize(22)
    for tick in ax.yaxis.get_major_ticks():
        tick.label1.set_fontweight('medium')
        tick.label1.set_fontsize(22)    
    for tick in cbar.ax.xaxis.get_ticklabels():
        tick.set_weight('medium')
        tick.set_fontsize(22)

    plt.figtext(0.67,0.94, 'Valid: ' + valid_datestr, fontsize = 18, fontweight = 'medium')
    
    plt.savefig(PLOTDIR + sim + '_' + plot_var_name + '_' + cs + '_' + valid_datestr + 'Z.png')
    plt.close('all')





