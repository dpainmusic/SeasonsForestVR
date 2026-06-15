{
	"patcher" : {
		"fileversion" : 1,
		"appversion" : { "major" : 8, "minor" : 5, "revision" : 5, "architecture" : "x64", "modernui" : 1 },
		"classnamespace" : "box",
		"rect" : [ 60.0, 80.0, 900.0, 700.0 ],
		"openinpresentation" : 1,
		"comment" : "DrumSplitter -- drop a drum loop, hit Separate; the Node host runs the drumsplit engine, loads each separated drum into a buffer~ pad (C1..), and makeclip.js writes the reconstructed groove as a MIDI clip. See device/README.md to finish this into an .amxd.",
		"boxes" : [
			{ "box" : { "maxclass" : "comment", "text" : "DRUM SPLITTER", "id" : "txt-1", "numinlets" : 1, "numoutlets" : 0, "fontsize" : 16.0, "patching_rect" : [ 20.0, 10.0, 200.0, 26.0 ], "presentation" : 1, "presentation_rect" : [ 16.0, 8.0, 200.0, 26.0 ] } },

			{ "box" : { "maxclass" : "live.drop", "id" : "obj-drop", "numinlets" : 1, "numoutlets" : 4, "outlettype" : [ "", "", "", "" ], "patching_rect" : [ 20.0, 50.0, 200.0, 40.0 ], "presentation" : 1, "presentation_rect" : [ 16.0, 44.0, 200.0, 40.0 ] } },
			{ "box" : { "maxclass" : "textbutton", "text" : "Separate", "id" : "obj-go", "numinlets" : 1, "numoutlets" : 3, "outlettype" : [ "", "", "int" ], "patching_rect" : [ 240.0, 50.0, 90.0, 40.0 ], "presentation" : 1, "presentation_rect" : [ 230.0, 44.0, 90.0, 40.0 ] } },
			{ "box" : { "maxclass" : "message", "text" : "drop a loop...", "id" : "obj-status", "numinlets" : 2, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 110.0, 360.0, 22.0 ], "presentation" : 1, "presentation_rect" : [ 16.0, 96.0, 360.0, 22.0 ] } },
			{ "box" : { "maxclass" : "comment", "text" : "Pads: C1 Kick  C#1 Snare  D1 Hi-Hat  D#1 Toms  E1 Cymbals", "id" : "txt-2", "numinlets" : 1, "numoutlets" : 0, "patching_rect" : [ 20.0, 140.0, 380.0, 20.0 ], "presentation" : 1, "presentation_rect" : [ 16.0, 124.0, 380.0, 20.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "prepend separate", "id" : "obj-prep", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 180.0, 110.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "zl reg", "id" : "obj-reg", "numinlets" : 2, "numoutlets" : 2, "outlettype" : [ "", "" ], "patching_rect" : [ 20.0, 215.0, 60.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "append chromatic", "id" : "obj-app", "numinlets" : 2, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 250.0, 110.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "node.script drumsplit.host.js @autostart 1 @watch 1", "id" : "obj-node", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "", "bang" ], "patching_rect" : [ 20.0, 290.0, 320.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "route status bpm sample note ready notes_count error", "id" : "obj-route", "numinlets" : 1, "numoutlets" : 8, "outlettype" : [ "", "", "", "", "", "", "", "" ], "patching_rect" : [ 20.0, 330.0, 430.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "prepend set", "id" : "obj-setstatus", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 370.0, 80.0, 22.0 ] } },
			{ "box" : { "maxclass" : "flonum", "id" : "obj-bpm", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "", "bang" ], "patching_rect" : [ 130.0, 370.0, 60.0, 22.0 ], "presentation" : 1, "presentation_rect" : [ 230.0, 96.0, 60.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "route kick snare hihat tom cymbal", "id" : "obj-rdrum", "numinlets" : 1, "numoutlets" : 6, "outlettype" : [ "", "", "", "", "", "" ], "patching_rect" : [ 230.0, 410.0, 230.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "prepend replace", "id" : "obj-rk", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 230.0, 450.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "prepend replace", "id" : "obj-rs", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 340.0, 450.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "prepend replace", "id" : "obj-rh", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 450.0, 450.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "prepend replace", "id" : "obj-rt", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 560.0, 450.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "prepend replace", "id" : "obj-rc", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 670.0, 450.0, 100.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "buffer~ ds_kick", "id" : "obj-bk", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "float", "bang" ], "patching_rect" : [ 230.0, 490.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "buffer~ ds_snare", "id" : "obj-bs", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "float", "bang" ], "patching_rect" : [ 340.0, 490.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "buffer~ ds_hihat", "id" : "obj-bh", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "float", "bang" ], "patching_rect" : [ 450.0, 490.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "buffer~ ds_tom", "id" : "obj-bt", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "float", "bang" ], "patching_rect" : [ 560.0, 490.0, 100.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "buffer~ ds_cymbal", "id" : "obj-bc", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "float", "bang" ], "patching_rect" : [ 670.0, 490.0, 100.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "ds_voice 36 ds_kick", "id" : "obj-vk", "numinlets" : 0, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 230.0, 540.0, 120.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "ds_voice 37 ds_snare", "id" : "obj-vs", "numinlets" : 0, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 360.0, 540.0, 120.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "ds_voice 38 ds_hihat", "id" : "obj-vh", "numinlets" : 0, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 490.0, 540.0, 120.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "ds_voice 39 ds_tom", "id" : "obj-vt", "numinlets" : 0, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 620.0, 540.0, 120.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "ds_voice 40 ds_cymbal", "id" : "obj-vc", "numinlets" : 0, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 750.0, 540.0, 120.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "plugout~", "id" : "obj-out", "numinlets" : 2, "numoutlets" : 0, "patching_rect" : [ 230.0, 600.0, 80.0, 22.0 ] } },

			{ "box" : { "maxclass" : "newobj", "text" : "prepend build", "id" : "obj-build", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 410.0, 90.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "js makeclip.js", "id" : "obj-js", "numinlets" : 1, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 20.0, 450.0, 100.0, 22.0 ] } }
		],
		"lines" : [
			{ "patchline" : { "source" : [ "obj-drop", 0 ], "destination" : [ "obj-prep", 0 ] } },
			{ "patchline" : { "source" : [ "obj-prep", 0 ], "destination" : [ "obj-reg", 0 ] } },
			{ "patchline" : { "source" : [ "obj-go", 0 ], "destination" : [ "obj-reg", 0 ] } },
			{ "patchline" : { "source" : [ "obj-reg", 0 ], "destination" : [ "obj-app", 0 ] } },
			{ "patchline" : { "source" : [ "obj-app", 0 ], "destination" : [ "obj-node", 0 ] } },

			{ "patchline" : { "source" : [ "obj-node", 0 ], "destination" : [ "obj-route", 0 ] } },
			{ "patchline" : { "source" : [ "obj-route", 0 ], "destination" : [ "obj-setstatus", 0 ] } },
			{ "patchline" : { "source" : [ "obj-setstatus", 0 ], "destination" : [ "obj-status", 0 ] } },
			{ "patchline" : { "source" : [ "obj-route", 6 ], "destination" : [ "obj-setstatus", 0 ] } },
			{ "patchline" : { "source" : [ "obj-route", 1 ], "destination" : [ "obj-bpm", 0 ] } },
			{ "patchline" : { "source" : [ "obj-route", 2 ], "destination" : [ "obj-rdrum", 0 ] } },
			{ "patchline" : { "source" : [ "obj-route", 4 ], "destination" : [ "obj-build", 0 ] } },
			{ "patchline" : { "source" : [ "obj-build", 0 ], "destination" : [ "obj-js", 0 ] } },

			{ "patchline" : { "source" : [ "obj-rdrum", 0 ], "destination" : [ "obj-rk", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rdrum", 1 ], "destination" : [ "obj-rs", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rdrum", 2 ], "destination" : [ "obj-rh", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rdrum", 3 ], "destination" : [ "obj-rt", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rdrum", 4 ], "destination" : [ "obj-rc", 0 ] } },

			{ "patchline" : { "source" : [ "obj-rk", 0 ], "destination" : [ "obj-bk", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rs", 0 ], "destination" : [ "obj-bs", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rh", 0 ], "destination" : [ "obj-bh", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rt", 0 ], "destination" : [ "obj-bt", 0 ] } },
			{ "patchline" : { "source" : [ "obj-rc", 0 ], "destination" : [ "obj-bc", 0 ] } },

			{ "patchline" : { "source" : [ "obj-vk", 0 ], "destination" : [ "obj-out", 0 ] } },
			{ "patchline" : { "source" : [ "obj-vk", 0 ], "destination" : [ "obj-out", 1 ] } },
			{ "patchline" : { "source" : [ "obj-vs", 0 ], "destination" : [ "obj-out", 0 ] } },
			{ "patchline" : { "source" : [ "obj-vs", 0 ], "destination" : [ "obj-out", 1 ] } },
			{ "patchline" : { "source" : [ "obj-vh", 0 ], "destination" : [ "obj-out", 0 ] } },
			{ "patchline" : { "source" : [ "obj-vh", 0 ], "destination" : [ "obj-out", 1 ] } },
			{ "patchline" : { "source" : [ "obj-vt", 0 ], "destination" : [ "obj-out", 0 ] } },
			{ "patchline" : { "source" : [ "obj-vt", 0 ], "destination" : [ "obj-out", 1 ] } },
			{ "patchline" : { "source" : [ "obj-vc", 0 ], "destination" : [ "obj-out", 0 ] } },
			{ "patchline" : { "source" : [ "obj-vc", 0 ], "destination" : [ "obj-out", 1 ] } }
		]
	}
}
