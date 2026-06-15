{
	"patcher" : {
		"fileversion" : 1,
		"appversion" : { "major" : 8, "minor" : 5, "revision" : 5, "architecture" : "x64", "modernui" : 1 },
		"classnamespace" : "box",
		"rect" : [ 60.0, 80.0, 520.0, 520.0 ],
		"comment" : "ds_voice  <noteNumber> <bufferName> -- one drum pad: triggers a one-shot from a named buffer~ when its MIDI note arrives, scaled by velocity. Output is a signal on out~ 1.",
		"boxes" : [
			{ "box" : { "maxclass" : "newobj", "text" : "notein", "id" : "obj-1", "numinlets" : 1, "numoutlets" : 3, "outlettype" : [ "", "", "" ], "patching_rect" : [ 30.0, 30.0, 50.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "stripnote", "id" : "obj-2", "numinlets" : 2, "numoutlets" : 2, "outlettype" : [ "", "" ], "patching_rect" : [ 30.0, 70.0, 70.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "select #1", "id" : "obj-3", "numinlets" : 2, "numoutlets" : 2, "outlettype" : [ "bang", "" ], "patching_rect" : [ 30.0, 110.0, 70.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "/ 127.", "id" : "obj-4", "numinlets" : 2, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 120.0, 110.0, 50.0, 22.0 ] } },
			{ "box" : { "maxclass" : "message", "text" : "0, 2000 2000", "id" : "obj-5", "numinlets" : 2, "numoutlets" : 1, "outlettype" : [ "" ], "patching_rect" : [ 30.0, 150.0, 90.0, 22.0 ], "comment" : "scrub 0->2000ms over 2000ms = play one-shot at 1:1" } },
			{ "box" : { "maxclass" : "newobj", "text" : "line~", "id" : "obj-6", "numinlets" : 2, "numoutlets" : 2, "outlettype" : [ "signal", "bang" ], "patching_rect" : [ 30.0, 190.0, 50.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "play~ #2", "id" : "obj-7", "numinlets" : 1, "numoutlets" : 2, "outlettype" : [ "signal", "bang" ], "patching_rect" : [ 30.0, 230.0, 70.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "*~ 0.", "id" : "obj-8", "numinlets" : 2, "numoutlets" : 1, "outlettype" : [ "signal" ], "patching_rect" : [ 30.0, 290.0, 80.0, 22.0 ] } },
			{ "box" : { "maxclass" : "newobj", "text" : "out~ 1", "id" : "obj-9", "numinlets" : 1, "numoutlets" : 0, "patching_rect" : [ 30.0, 340.0, 50.0, 22.0 ] } }
		],
		"lines" : [
			{ "patchline" : { "source" : [ "obj-1", 0 ], "destination" : [ "obj-2", 0 ] } },
			{ "patchline" : { "source" : [ "obj-1", 1 ], "destination" : [ "obj-2", 1 ] } },
			{ "patchline" : { "source" : [ "obj-2", 0 ], "destination" : [ "obj-3", 0 ] } },
			{ "patchline" : { "source" : [ "obj-2", 1 ], "destination" : [ "obj-4", 0 ] } },
			{ "patchline" : { "source" : [ "obj-3", 0 ], "destination" : [ "obj-5", 0 ] } },
			{ "patchline" : { "source" : [ "obj-4", 0 ], "destination" : [ "obj-8", 1 ] } },
			{ "patchline" : { "source" : [ "obj-5", 0 ], "destination" : [ "obj-6", 0 ] } },
			{ "patchline" : { "source" : [ "obj-6", 0 ], "destination" : [ "obj-7", 0 ] } },
			{ "patchline" : { "source" : [ "obj-7", 0 ], "destination" : [ "obj-8", 0 ] } },
			{ "patchline" : { "source" : [ "obj-8", 0 ], "destination" : [ "obj-9", 0 ] } }
		]
	}
}
